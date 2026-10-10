"""Tamper-evident falsification log (HIGH J-020 2026-10-10).

The falsification log (~/workspace/compute/falsification.jsonl) records every
proven defect found by dogfood tracks and red-team waves. J-020 demonstrated
it was forgeable: no hash chain, no signatures, no readers -- a forged
backdated entry and an in-place severity edit were both undetectable.

This module makes the log tamper-evident:

  - Every appended entry carries ``prev_hash`` (the previous entry's
    ``entry_hash``) and ``entry_hash`` (sha256 over the canonical entry
    body). Altering any entry breaks every later link.
  - The 171 legacy entries (written before chaining existed) are NOT
    rewritten -- history is append-only. Instead, the first chained entry
    anchors them: its ``prev_hash`` is ``GENESIS:<sha256 of all preceding
    raw bytes>``. Tampering with a legacy line breaks the anchor.
  - ``verify()`` walks the file and reports every break with line numbers.
  - Appends take an exclusive flock, so concurrent lanes cannot interleave
    partial lines.

CLI:
    python3 -m pipeline.falsification verify [--path P]
    python3 -m pipeline.falsification append --entry-file E.json [--path P]

Convention for lanes: append via this module, never by raw ``>>``.
"""

from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = "falsification-entry/1"
DEFAULT_PATH = Path(__file__).resolve().parent.parent / "falsification.jsonl"


def _canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _entry_hash(prev_hash: str, seq: int, chained_at: str, entry: dict) -> str:
    body = {"schema": SCHEMA, "seq": seq, "prev_hash": prev_hash,
            "chained_at": chained_at, "entry": entry}
    return _sha256_hex(_canonical(body))


def _is_chained(obj: dict) -> bool:
    return isinstance(obj, dict) and "entry_hash" in obj


def append(path: str | Path, fields: dict) -> dict:
    """Append a falsification entry, hash-chained. Returns the sealed line.

    ``fields`` is the entry payload (claim_id, severity, evidence, ...).
    Raises ValueError on non-JSON-able fields, OSError on I/O failure.
    """
    p = Path(path)
    try:
        _canonical(fields)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"falsification append: fields not JSON-canonical: {exc}")
    sealed: dict = {}
    with open(p, "a+", encoding="utf-8") as fh:
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
        try:
            fh.seek(0)
            raw = fh.read()
            lines = [ln for ln in raw.split("\n") if ln.strip()]
            prev_hash = None
            for ln in reversed(lines):
                try:
                    obj = json.loads(ln)
                except json.JSONDecodeError:
                    continue
                if _is_chained(obj):
                    prev_hash = obj["entry_hash"]
                    break
            if prev_hash is None:
                # First chained entry: anchor all preceding raw bytes
                # (legacy pre-chain entries). Tampering with them later
                # breaks this anchor.
                prev_hash = "GENESIS:" + _sha256_hex(raw.encode("utf-8"))
            seq = len(lines) + 1
            chained_at = _utc_iso()
            entry_hash = _entry_hash(prev_hash, seq, chained_at, fields)
            sealed = {"schema": SCHEMA, "seq": seq, "prev_hash": prev_hash,
                      "chained_at": chained_at, "entry": fields,
                      "entry_hash": entry_hash}
            fh.seek(0, 2)
            fh.write(json.dumps(sealed, sort_keys=True, ensure_ascii=False)
                     + "\n")
            fh.flush()
        finally:
            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
    return sealed


def verify(path: str | Path) -> list[str]:
    """Verify the hash chain. Returns violations (empty = valid)."""
    p = Path(path)
    violations: list[str] = []
    if not p.exists():
        return [f"missing log file: {p}"]
    raw_lines = p.read_text(encoding="utf-8").split("\n")
    # Drop the trailing empty string from a final newline, keep interior
    # blanks as parse violations.
    if raw_lines and raw_lines[-1] == "":
        raw_lines.pop()
    legacy_bytes = b""
    saw_chained = False
    expected_prev: str | None = None
    for idx, ln in enumerate(raw_lines, start=1):
        if not ln.strip():
            violations.append(f"line {idx}: blank line in log")
            continue
        try:
            obj = json.loads(ln)
        except json.JSONDecodeError as exc:
            violations.append(f"line {idx}: invalid JSON ({exc})")
            continue
        if not _is_chained(obj):
            if saw_chained:
                violations.append(
                    f"line {idx}: unchained entry after chained entries "
                    f"(chain broken by raw append)")
            else:
                legacy_bytes += (ln + "\n").encode("utf-8")
            continue
        # Chained entry: verify linkage then content hash.
        saw_chained = True
        prev_hash = obj.get("prev_hash")
        if expected_prev is None:
            # First chained entry: prev must anchor the legacy prefix.
            anchor = "GENESIS:" + _sha256_hex(legacy_bytes)
            if prev_hash != anchor:
                violations.append(
                    f"line {idx}: legacy anchor mismatch -- entries before "
                    f"the chain were modified (or the anchor is forged)")
        elif prev_hash != expected_prev:
            violations.append(
                f"line {idx}: prev_hash mismatch -- chain link broken "
                f"(entry replaced or reordered)")
        body_hash = _entry_hash(obj.get("prev_hash", ""), obj.get("seq", 0),
                                obj.get("chained_at", ""), obj.get("entry", {}))
        if body_hash != obj.get("entry_hash"):
            violations.append(
                f"line {idx}: entry_hash mismatch -- entry content was "
                f"altered after sealing")
        expected_prev = obj.get("entry_hash")
    return violations


def _cmd_verify(args: argparse.Namespace) -> int:
    violations = verify(args.path)
    if not violations:
        print(f"falsification chain OK: {args.path}")
        return 0
    print(f"falsification chain BROKEN: {args.path}")
    for v in violations:
        print(f"  - {v}")
    return 1


def _cmd_append(args: argparse.Namespace) -> int:
    try:
        fields = json.loads(Path(args.entry_file).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"append: cannot read entry file: {exc}", file=sys.stderr)
        return 2
    if not isinstance(fields, dict):
        print("append: entry file must contain a JSON object", file=sys.stderr)
        return 2
    try:
        sealed = append(args.path, fields)
    except (ValueError, OSError) as exc:
        print(f"append failed: {exc}", file=sys.stderr)
        return 1
    print(json.dumps({"seq": sealed["seq"],
                      "entry_hash": sealed["entry_hash"]}))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="pipeline.falsification")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub_verify = sub.add_parser("verify", help="verify the hash chain")
    sub_verify.add_argument("--path", default=str(DEFAULT_PATH),
                            help="falsification log path")
    ap_append = sub.add_parser("append", help="append a chained entry")
    ap_append.add_argument("--path", default=str(DEFAULT_PATH),
                           help="falsification log path")
    ap_append.add_argument("--entry-file", required=True,
                           help="JSON file containing the entry object")
    args = ap.parse_args(argv)
    if args.cmd == "verify":
        return _cmd_verify(args)
    return _cmd_append(args)


if __name__ == "__main__":
    raise SystemExit(main())
