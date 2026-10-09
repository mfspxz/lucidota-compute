"""
File integrity for the compute trust layer — closes falsification RT-C1.

Trust files (registry.json, capability.json, budget.json, calls.jsonl,
executions.jsonl, queue.jsonl, routing-observations.jsonl, falsification.jsonl)
were plain files with no integrity: a poisoned capability.json steered real
allocation, and the decision hash just re-hashed the poison.

This module provides:

1. Hash-chained append-only logs.
   append_chained(path, record) -> record with _seq, _prev_hash, _record_hash.
   Chain: record_hash = sha256(prev_hash + ":" + seq + ":" + canonical(record)).
   The first chained record anchors on the exact pre-existing bytes
   ("GENESIS:sha256:<hex>" or "GENESIS:empty"), so legacy unchained content
   is committed to, not ignored.
   verify_chain(path) -> (ok, first_bad_line_1based). Detects: byte tampering
   in any record, inserted unchained records after chain start, seq/prev
   mismatch, unparseable lines.

2. Snapshot sealing for point-in-time files (registry.json, capability.json).
   seal(path) writes <path>.sha256 (sha256sum-compatible) and
   <path>.seal.json (manifest: content hash, size, sealed_at, and for
   chained logs the chain head + record count, which detects truncation).
   verify_seal(path) -> (ok, detail).

3. Receipt binding.
   verify_receipt(receipt) checks a router.decide() receipt's registry_hash /
   capability_hash against the sealed files: seal integrity first (untampered
   since seal), then content-hash equality (unchanged since decision).

Stdlib only. No changes to router.py / governor.py.
"""
from __future__ import annotations

import fcntl
import hashlib
import json
import os
import tempfile
import time
from pathlib import Path

COMPUTE_DIR = Path(__file__).resolve().parent
# Chain metadata keys. Hash input excludes every key starting with "_".
_META_PREFIX = "_"

# Trust files covered by this module.
TRUST_FILES = {
    "registry": COMPUTE_DIR / "registry.json",
    "capability": Path.home() / "workspace/nvidia-usage/capability.json",
    "budget": Path.home() / "workspace/nvidia-usage/budget.json",
    "calls": Path.home() / "workspace/nvidia-usage/calls.jsonl",
    "executions": COMPUTE_DIR / "executions.jsonl",
    "queue": COMPUTE_DIR / "queue.jsonl",
    "observations": COMPUTE_DIR / "routing-observations.jsonl",
    "falsification": COMPUTE_DIR / "falsification.jsonl",
}

# Chained logs: every record appended through this module gets chain fields.
CHAINED_LOGS = ("executions", "falsification")


def _canonical(obj) -> str:
    # ensure_ascii=False is REQUIRED for cross-implementation parity:
    # the Rust reference (pl::canon, serde_json::to_string) emits raw UTF-8.
    # ensure_ascii=True would \uXXXX-escape non-ASCII and break hash identity
    # (XIMPL-1). All records chained BEFORE commit c206bfd (2026-10-08) were
    # hashed with ensure_ascii=True; see _canonical_legacy() and the migration
    # fallback in verify_chain().
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False)


def _canonical_legacy(obj) -> str:
    # Pre-XIMPL-1 canonicalization (ensure_ascii=True). Kept ONLY so
    # verify_chain() can validate records chained under the old scheme.
    # Never used for new writes — history is append-only, new records use
    # _canonical(). Deterministic, so accepting both cannot open a forgery
    # vector: a forged record still fails both computations.
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True)


def _strip_meta(record: dict) -> dict:
    return {k: v for k, v in record.items() if not k.startswith(_META_PREFIX)}


def _record_hash(prev_hash: str, seq: int, record: dict) -> str:
    payload = f"{prev_hash}:{seq}:{_canonical(_strip_meta(record))}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _record_hash_legacy(prev_hash: str, seq: int, record: dict) -> str:
    # Hash under the pre-XIMPL-1 (ensure_ascii=True) canonicalization.
    # Verification fallback only — see verify_chain().
    payload = f"{prev_hash}:{seq}:{_canonical_legacy(_strip_meta(record))}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _locked(path: Path):
    """Inter-process exclusive lock, held across read-modify-append."""
    lock_path = path.with_name(path.name + ".lock")
    fh = open(lock_path, "w")
    fcntl.flock(fh, fcntl.LOCK_EX)
    return fh


def atomic_append_jsonl(path: str | Path, record: dict) -> dict:
    """Crash-atomic append of one JSONL record.

    Writes the full new file content to a tmp file, fsyncs it, then
    os.replace()s it over the target and fsyncs the directory. A SIGKILL
    at any point leaves the old file or the new file — never a torn
    partial line. Callers must hold an inter-process lock across
    read-modify-write (see _locked) to avoid lost updates.
    """
    import os
    path = Path(path)
    data = (_canonical(record) + "\n").encode("utf-8")
    existing = path.read_bytes() if path.exists() else b""
    tmp = path.with_name(f"{path.name}.tmp-{os.getpid()}")
    with open(tmp, "wb") as f:
        f.write(existing)
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)
    dfd = os.open(path.parent, os.O_DIRECTORY)
    try:
        os.fsync(dfd)
    finally:
        os.close(dfd)
    return record


def _read_chunks(path: Path) -> list[bytes]:
    """Raw lines of the file; [] when missing. Writer contract: \\n-terminated."""
    if not path.exists():
        return []
    raw = path.read_bytes()
    if not raw:
        return []
    chunks = raw.split(b"\n")
    if chunks and chunks[-1] == b"":
        chunks.pop()
    return chunks


def _genesis_prev(chunks: list[bytes]) -> str:
    if not chunks:
        return "GENESIS:empty"
    prefix = b"\n".join(chunks) + b"\n"
    return "GENESIS:sha256:" + hashlib.sha256(prefix).hexdigest()


def append_chained(path: str | Path, record: dict) -> dict:
    """
    Append record to a JSONL log with hash-chain fields.
    Returns the record as written (with _seq, _prev_hash, _record_hash).
    Safe across processes (file lock); safe to mix with legacy unchained
    prefix records (they become the genesis anchor).
    """
    path = Path(path)
    rec = dict(record)
    lock = _locked(path)
    try:
        chunks = _read_chunks(path)
        seq = len(chunks)
        # Find the last chained record's head by walking backwards: the
        # tail line may be corrupt/unchained while earlier records chain.
        prev = None
        for chunk in reversed(chunks):
            try:
                tail = json.loads(chunk.decode("utf-8"))
            except Exception:
                continue
            if isinstance(tail, dict) and tail.get("_record_hash"):
                prev = tail["_record_hash"]
                break
        if prev is None:
            prev = _genesis_prev(chunks)
        rec["_seq"] = seq
        rec["_prev_hash"] = prev
        rec["_record_hash"] = _record_hash(prev, seq, rec)
        with open(path, "a", encoding="utf-8") as f:
            f.write(_canonical(rec) + "\n")
        return rec
    finally:
        lock.close()


def verify_chain(path: str | Path) -> tuple[bool, int]:
    """
    Verify the hash chain of a JSONL log.
    Returns (True, -1) when every record checks out, else
    (False, <1-based line number of the first bad record>).
    A file with no chained records verifies as (True, -1) — see
    chain_info() for whether a chain is actually present.
    """
    path = Path(path)
    chunks = _read_chunks(path)
    prev = None
    chain_started = False
    for i, chunk in enumerate(chunks):
        lineno = i + 1
        try:
            rec = json.loads(chunk.decode("utf-8"))
        except Exception:
            return False, lineno
        if not isinstance(rec, dict):
            return False, lineno
        rhash = rec.get("_record_hash")
        if rhash is None:
            # Unchained record: legal only before the chain starts
            # (legacy prefix, covered by the genesis anchor).
            if chain_started:
                return False, lineno
            continue
        chain_started = True
        expected_prev = _genesis_prev(chunks[:i]) if prev is None else prev
        if rec.get("_seq") != i:
            return False, lineno
        if rec.get("_prev_hash") != expected_prev:
            return False, lineno
        # Migration-aware hash check (XIMPL-1 ensure_ascii change, c206bfd):
        # records chained before 2026-10-08 hashed ensure_ascii=True.
        # A record is valid iff its stored hash matches EITHER deterministic
        # computation. Both computations are fixed functions of the record,
        # so accepting both cannot open a forgery vector.
        if (_record_hash(rec["_prev_hash"], rec["_seq"], rec) != rhash
                and _record_hash_legacy(rec["_prev_hash"], rec["_seq"], rec)
                != rhash):
            return False, lineno
        prev = rhash
    return True, -1


def chain_info(path: str | Path) -> dict:
    """Detail about a log's chain state (beyond the ok/bad verdict)."""
    path = Path(path)
    chunks = _read_chunks(path)
    chained = unchained = 0
    head = None
    for chunk in chunks:
        try:
            rec = json.loads(chunk.decode("utf-8"))
        except Exception:
            continue
        if isinstance(rec, dict) and rec.get("_record_hash"):
            chained += 1
            head = rec["_record_hash"]
        else:
            unchained += 1
    ok, bad = verify_chain(path)
    return {"path": str(path), "records": len(chunks), "chained": chained,
            "unchained": unchained, "head": head, "ok": ok,
            "first_bad_line": bad}


# ---------------------------------------------------------------- sealing

def content_hash(path: str | Path) -> str:
    """
    Canonical content hash of a JSON file — the same construction
    router.decide() uses for receipt registry_hash / capability_hash
    (16-char prefix of the canonical sha256).
    """
    path = Path(path)
    return hashlib.sha256(
        _canonical(json.loads(path.read_text())).encode()).hexdigest()[:16]


def file_hash(path: str | Path) -> str:
    """Raw-bytes sha256 of a file (tamper detection, formatting-sensitive)."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def _build_manifest(path: Path, digest: str, size: int) -> dict:
    """Manifest for a sealed file. Shared by seal() and seal_bytes() so the
    format cannot drift between the two writers."""
    manifest = {
        "sealed_path": str(path),
        "sha256": digest,
        "size_bytes": size,
        "sealed_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "sealed_by": "compute/integrity.py",
        "chain_head": None,
        "record_count": None,
    }
    if path.suffix == ".jsonl":
        info = chain_info(path)
        manifest["chain_head"] = info["head"]
        manifest["record_count"] = info["records"]
    return manifest


def _atomic_write_text(path: Path, text: str) -> None:
    """Write a small file atomically: temp in the same directory + fsync +
    os.replace. Readers never see a torn seal file (a torn seal would fail
    closed under verify_seal, but atomicity removes even that)."""
    fd, tmp_name = tempfile.mkstemp(prefix=path.name + ".",
                                     suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_name, path)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def seal(path: str | Path) -> dict:
    """
    Seal a trust file. Writes <path>.sha256 (sha256sum-compatible line) and
    <path>.seal.json (manifest). For chained JSONL logs the manifest also
    records the chain head and record count, which detects truncation.
    Returns the manifest.
    """
    path = Path(path)
    data = path.read_bytes()
    return seal_bytes(path, data)


def seal_bytes(path: str | Path, data: bytes) -> dict:
    """
    Seal known bytes for a trust file (atomic variant of seal()). Computes
    the manifest over `data` instead of re-reading the file from disk, and
    writes both seal artifacts atomically. Intended for writers that know
    the exact bytes they are about to commit: seal the bytes first, then
    commit the data file — a seal-write failure then leaves the original
    file untouched, and no reader can ever observe a sealed hash for bytes
    that were never committed (any crash interleaving fails closed under
    verify_seal: hash mismatch, never false trust).
    Returns the manifest.
    """
    path = Path(path)
    manifest = _build_manifest(path, hashlib.sha256(data).hexdigest(),
                               len(data))
    _atomic_write_text(path.with_name(path.name + ".sha256"),
                       f"{manifest['sha256']}  {path.name}\n")
    _atomic_write_text(path.with_name(path.name + ".seal.json"),
                       _canonical(manifest) + "\n")
    return manifest


def verify_seal(path: str | Path) -> tuple[bool, dict]:
    """
    Verify a sealed file. Returns (ok, detail) where detail names the
    exact failure: missing seal, hash mismatch, size mismatch, chain head
    mismatch, or record-count mismatch (truncation).
    """
    path = Path(path)
    detail: dict = {"path": str(path)}
    man_path = path.with_name(path.name + ".seal.json")
    sum_path = path.with_name(path.name + ".sha256")
    if not man_path.exists() or not sum_path.exists():
        detail["reason"] = "missing seal artifacts"
        return False, detail
    try:
        manifest = json.loads(man_path.read_text())
    except Exception as e:
        detail["reason"] = f"manifest unparseable: {e}"
        return False, detail
    actual = file_hash(path) if path.exists() else "missing"
    detail["expected_sha256"] = manifest.get("sha256")
    detail["actual_sha256"] = actual
    if actual != manifest.get("sha256"):
        detail["reason"] = "content hash mismatch — file modified since seal"
        return False, detail
    try:
        recorded = sum_path.read_text().split()[0]
    except Exception:
        recorded = None
    if recorded != manifest.get("sha256"):
        detail["reason"] = ".sha256 sidecar disagrees with manifest"
        return False, detail
    if path.stat().st_size != manifest.get("size_bytes"):
        detail["reason"] = "size mismatch"
        return False, detail
    if manifest.get("record_count") is not None:
        info = chain_info(path)
        if info["records"] != manifest["record_count"]:
            detail["reason"] = (
                f"record count {info['records']} != sealed "
                f"{manifest['record_count']} — truncation or deletion")
            return False, detail
        if info["head"] != manifest.get("chain_head"):
            detail["reason"] = "chain head mismatch"
            return False, detail
    detail["reason"] = "seal valid"
    detail["sealed_at"] = manifest.get("sealed_at")
    return True, detail


# ---------------------------------------------------------------- receipts

def verify_receipt(receipt: dict) -> dict:
    """
    Bind a router.decide() receipt to the sealed trust files.

    For registry.json and capability.json, in order:
      1. the seal must verify (file untampered since sealing), then
      2. the receipt's *_hash must equal the file's canonical content hash
         (file semantically unchanged since the decision).

    Returns per-file verdicts plus rollups. "replayable" is True only when
    both files are sealed-valid AND match the receipt — i.e. the exact
    decision inputs can be reproduced.
    """
    out: dict = {"files": {}}
    for name, key in (("registry", "registry_hash"),
                      ("capability", "capability_hash")):
        fpath = TRUST_FILES[name]
        f: dict = {"path": str(fpath)}
        seal_ok, seal_detail = verify_seal(fpath)
        f["seal_ok"] = seal_ok
        f["seal_detail"] = seal_detail.get("reason")
        receipt_hash = (receipt or {}).get(key)
        f["receipt_hash"] = receipt_hash
        if seal_ok:
            try:
                current = content_hash(fpath)
            except Exception as e:
                current = f"unreadable: {e}"
            f["current_content_hash"] = current
            f["hash_match"] = (receipt_hash == current)
        else:
            f["current_content_hash"] = None
            f["hash_match"] = False
        out["files"][name] = f
    out["sealed_ok"] = all(v["seal_ok"] for v in out["files"].values())
    out["replayable"] = all(v["seal_ok"] and v["hash_match"]
                            for v in out["files"].values())
    return out


if __name__ == "__main__":
    import sys as _s
    if len(_s.argv) > 2 and _s.argv[1] == "verify":
        ok, bad = verify_chain(_s.argv[2])
        print("chain ok" if ok else f"CHAIN BROKEN at line {bad}")
    elif len(_s.argv) > 2 and _s.argv[1] == "seal":
        print(json.dumps(seal(_s.argv[2]), indent=1))
    elif len(_s.argv) > 2 and _s.argv[1] == "verify-seal":
        ok, detail = verify_seal(_s.argv[2])
        print("seal ok" if ok else f"SEAL BROKEN: {detail.get('reason')}")
    else:
        for name in CHAINED_LOGS:
            info = chain_info(TRUST_FILES[name])
            print(f"{name}: {info['chained']}/{info['records']} chained, "
                  f"ok={info['ok']}")
