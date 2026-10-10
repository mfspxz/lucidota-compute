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
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = "falsification-entry/1"
WITNESS_SCHEMA = "falsification-witness/1"
DEFAULT_PATH = Path(__file__).resolve().parent.parent / "falsification.jsonl"
#: The witness publishes the chain head (seq + entry_hash) to a separate
#: file. MEDIUM J-020-residual (wave7 2026-10-10): verify() compared only
#: against the file's own contents, so tail truncation and full rewrite
#: (recomputing the chain via this module) both verified clean. The
#: witness defeats out-of-band edits (raw >>, editor truncations) that
#: never update it. Honest boundary: an actor with write access to BOTH
#: files who rewrites via this module still forges consistently -- true
#: independence needs an external append-only system (the ledger).
DEFAULT_WITNESS_PATH = Path(__file__).resolve().parent.parent / \
    "falsification.witness.json"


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


def append(path: str | Path, fields: dict,
           witness_path: str | Path | None = None) -> dict:
    """Append a falsification entry, hash-chained. Returns the sealed line.

    ``fields`` is the entry payload (claim_id, severity, evidence, ...).
    The chain head (seq + entry_hash) is published to the witness file
    (sibling ``falsification.witness.json`` by default) under its own
    lock, so out-of-band edits to the log are detectable by verify().
    Raises ValueError on non-JSON-able fields, OSError on I/O failure.
    """
    p = Path(path)
    wp = Path(witness_path) if witness_path is not None \
        else DEFAULT_WITNESS_PATH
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
            os.fsync(fh.fileno())
            # Publish the chain head to the witness file while still
            # holding the log lock: two concurrent appends cannot invert
            # witness/log order. A crash between the two leaves the
            # witness behind the log, which verify() treats as
            # stale-but-consistent, never as a break.
            witness = {"schema": WITNESS_SCHEMA, "seq": seq,
                       "entry_hash": entry_hash, "chained_at": chained_at,
                       "log": str(p)}
            wp.parent.mkdir(parents=True, exist_ok=True)
            with open(wp, "w", encoding="utf-8") as wf:
                fcntl.flock(wf.fileno(), fcntl.LOCK_EX)
                try:
                    wf.write(json.dumps(witness, sort_keys=True,
                                        ensure_ascii=False) + "\n")
                    wf.flush()
                    os.fsync(wf.fileno())
                finally:
                    fcntl.flock(wf.fileno(), fcntl.LOCK_UN)
        finally:
            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
    return sealed


def verify(path: str | Path,
           witness_path: str | Path | None = None) -> list[str]:
    """Verify the hash chain. Returns violations (empty = valid).

    When a witness file is given (or the default sibling exists), the
    published chain head is compared against the log tail: truncation
    or out-of-band rewrite that the in-file chain cannot see is
    reported as a witness mismatch. A missing witness is not a
    violation (fresh setups); a stale witness (behind the log, e.g.
    crash between writes) is not a violation either -- only a witness
    AHEAD of or DIVERGING from the log tail breaks.
    """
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
    tail_seq: int | None = None
    tail_hash: str | None = None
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
        tail_seq = obj.get("seq")
        tail_hash = obj.get("entry_hash")
    # Witness check: the published chain head must match the log tail.
    wp = Path(witness_path) if witness_path is not None \
        else DEFAULT_WITNESS_PATH
    if wp.exists() and tail_seq is not None:
        try:
            w = json.loads(wp.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            violations.append(f"witness unreadable: {wp} ({exc})")
            return violations
        w_seq = w.get("seq")
        w_hash = w.get("entry_hash")
        if w.get("schema") != WITNESS_SCHEMA:
            violations.append(f"witness schema mismatch: {wp}")
        elif w_seq == tail_seq and w_hash != tail_hash:
            violations.append(
                f"witness mismatch: published head seq={w_seq} hash "
                f"{str(w_hash)[:12]}... != log tail hash "
                f"{str(tail_hash)[:12]}... -- tail entry rewritten "
                f"out-of-band")
        elif isinstance(w_seq, int) and isinstance(tail_seq, int) \
                and w_seq > tail_seq:
            violations.append(
                f"witness mismatch: published head seq={w_seq} is ahead "
                f"of log tail seq={tail_seq} -- log truncated")
        # w_seq < tail_seq: stale witness (crash between writes); the
        # log itself verifies, so this is not a violation.
    return violations


def _cmd_verify(args: argparse.Namespace) -> int:
    violations = verify(args.path, witness_path=args.witness)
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
    sub_verify.add_argument("--witness", default=str(DEFAULT_WITNESS_PATH),
                            help="chain-head witness path")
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
