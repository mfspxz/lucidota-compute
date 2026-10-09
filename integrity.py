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
import threading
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


# ---------------------------------------------------------------------------
# Float codec + i64 interop pin — enforced at BOTH append boundaries
# (append_chained AND atomic_append_jsonl).
#
# LEDGER-FLOAT-1 (2026-10-08, ADR-FLOAT-1) adopted the {"$float": repr(f)}
# canonical encoding for floats. Wave-37 (pl-chained-parity-decisions) moved
# the encoding from ledger.record()'s boundary to the chained boundary so
# every chained log (executions.jsonl AND falsification.jsonl) gets the same
# guarantee: no raw float ever reaches the hash input, so every chained
# record is re-hashable by the Rust reference (canon::canonical rejects
# floats outright). Wave-39 (atomic-append-parity) extends the same boundary
# to atomic_append_jsonl (the non-chained path, e.g. dispatches.jsonl):
# floats are encoded and out-of-range integers rejected there too.
# Encoding (not rejection) preserves the audit trail for real float-valued
# fields like precision_requirement — the rejected alternative.
#
# PL-REQ-019 / XIMPL-2: the Rust reference also rejects integers outside the
# i64 range. _reject_out_of_range_ints enforces the same contract here,
# fail-closed at the write boundary. Verification stays migration-aware
# (verify_chain accepts whatever was validly chained under the rules at
# write time) — history is never rewritten to satisfy a new rule.
# ---------------------------------------------------------------------------

FLOAT_TAG = "$float"


def _encode_floats(obj):
    """Recursively encode floats as tagged strings: float f -> {"$float": repr(f)}.

    See the module note above (LEDGER-FLOAT-1 / ADR-FLOAT-1). repr() is the
    shortest round-trip form for IEEE 754 doubles, so decoding is exact.
    Idempotent: an already-encoded {"$float": s} dict passes through
    unchanged (its value is a string, not a float).
    """
    if isinstance(obj, float):
        return {FLOAT_TAG: repr(obj)}
    if isinstance(obj, dict):
        return {k: _encode_floats(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_encode_floats(v) for v in obj]
    return obj


class FloatTagError(ValueError):
    """Raised when a {"$float": s} dict cannot be decoded fail-closed.

    NIH-FIND-3 (2026-10-08): the tagged encoding has no structural
    collision guard — a legitimate payload dict {"$float": s} is
    indistinguishable from an encoded float at the byte level. Decode
    therefore validates strictly: s must parse as a float AND be
    exactly repr(f). Anything else raises here instead of guessing.
    """


def _decode_floats(obj):
    """Inverse of _encode_floats: {"$float": s} -> float(s), strictly.

    Tag-collision guard (NIH-FIND-3): the tag fires only when s is the
    exact repr() form _encode_floats would have emitted. Anything else
    raises FloatTagError instead of guessing. Residual honest gap: a
    legitimate payload dict byte-identical to an encoded float still
    decodes — no decode-side check can tell intent apart.
    """
    if isinstance(obj, dict):
        if set(obj.keys()) == {FLOAT_TAG} and isinstance(obj[FLOAT_TAG], str):
            s = obj[FLOAT_TAG]
            try:
                f = float(s)
            except ValueError:
                raise FloatTagError(
                    f"integrity: $float tag value {s!r} does not parse as a "
                    "float — refusing to guess (NIH-FIND-3 tag-collision guard)"
                )
            if repr(f) != s:
                raise FloatTagError(
                    f"integrity: $float tag value {s!r} is not repr-form "
                    f"(repr() gives {repr(f)!r}) — refusing to guess "
                    "(NIH-FIND-3 tag-collision guard)"
                )
            return f
        return {k: _decode_floats(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_decode_floats(v) for v in obj]
    return obj


_I64MIN = -(2**63)
_I64MAX = 2**63 - 1


def _reject_out_of_range_ints(obj, where: str = "record"):
    """Enforce the i64 interop contract (PL-REQ-019, XIMPL-2) at append boundaries.

    The Rust reference (canon::canonical) rejects integers outside i64
    range; writing one here would produce a record the reference can never
    re-hash. Fail-closed at the write boundary: raises ValueError, nothing
    is written. Wire-safe: the 2026-10-09 scan found zero out-of-range
    integers in any existing chained log, so no history is affected.
    """
    if isinstance(obj, bool):
        return
    if isinstance(obj, int):
        if obj < _I64MIN or obj > _I64MAX:
            raise ValueError(
                f"integrity: integer out of i64 interop range ({where}): "
                f"{obj!r} — refusing to chain (PL-REQ-019/XIMPL-2)")
        return
    if isinstance(obj, dict):
        for k, v in obj.items():
            _reject_out_of_range_ints(v, f"{where}.{k}")
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            _reject_out_of_range_ints(v, f"{where}[{i}]")


def _record_hash(prev_hash: str, seq: int, record: dict) -> str:
    payload = f"{prev_hash}:{seq}:{_canonical(_strip_meta(record))}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _record_hash_legacy(prev_hash: str, seq: int, record: dict) -> str:
    # Hash under the pre-XIMPL-1 (ensure_ascii=True) canonicalization.
    # Verification fallback only — see verify_chain().
    payload = f"{prev_hash}:{seq}:{_canonical_legacy(_strip_meta(record))}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _locked(path: Path):
    """Inter-process exclusive lock, held across read-modify-append.

    The held lock path is registered process-locally (see
    _exclusive_sidecars) so readers that take the shared sidecar lock
    (_locked_shared) can skip re-locking when the calling THREAD already
    holds the exclusive lock. flock does not nest: a second LOCK_EX/LOCK_SH
    on the same sidecar path from this process via a separate open()
    would block forever (self-deadlock). Callers: append_chained,
    ledger._emit_envelope, dispatch record appends, recovery.reanchor_suffix
    (which also calls verify_chain while holding this lock).
    """
    lock_path = path.with_name(path.name + ".lock")
    fh = open(lock_path, "w")
    fcntl.flock(fh, fcntl.LOCK_EX)
    key = (threading.get_ident(), str(lock_path))
    with _sidecar_guard:
        _exclusive_sidecars.add(key)
    return _SidecarLock(fh, key, shared=False)


def _locked_shared(path: Path):
    """Inter-process SHARED lock on the sidecar lock, for readers.

    C7C-001 fix: verify_chain used to read the file with no inter-process
    lock while append_chained writes under the sidecar <name>.lock LOCK_EX.
    A verifier racing an appender could observe a torn tail line and report
    spurious corruption on a file that verifies clean once appends stop.
    Taking LOCK_SH on the same sidecar makes the read wait for any
    in-flight read-modify-append to finish first, so the reader always
    sees complete lines (a prefix of the log at worst), never a torn line.

    Self-deadlock guard: if the calling THREAD already holds the exclusive
    sidecar lock for `path` (registered by _locked), no lock is taken —
    the caller is already serialized against other processes. The
    registry is keyed by thread ident: another thread racing an appender
    in this process must still take LOCK_SH (that is the whole fix).
    flock treats separate open()s independently, so re-locking from the
    same thread would hang.
    """
    lock_path = path.with_name(path.name + ".lock")
    key = (threading.get_ident(), str(lock_path))
    with _sidecar_guard:
        if key in _exclusive_sidecars:
            return _NoopLock()
    fh = open(lock_path, "w")
    fcntl.flock(fh, fcntl.LOCK_SH)
    return _SidecarLock(fh, key, shared=True)


# Process-local registry of (thread ident, sidecar path) on which THIS
# thread currently holds an exclusive lock (populated by _locked, cleared
# on close). Guards the _locked -> _locked_shared nesting
# (recovery.reanchor_suffix calls verify_chain while holding the
# exclusive lock on the same thread). Keyed per-thread: a verifier on a
# DIFFERENT thread than the appender must still block on LOCK_SH.
_sidecar_guard = threading.Lock()
_exclusive_sidecars: set[tuple[int, str]] = set()


class _SidecarLock:
    """Handle for a held sidecar inter-process lock.

    Returned by _locked / _locked_shared instead of the raw file object
    so close() can deregister the held-exclusive bookkeeping. All current
    callers only use .close(); __enter__/__exit__ are provided for
    future-proofing.
    """

    __slots__ = ("_fh", "_key", "_shared")

    def __init__(self, fh, key: str, shared: bool):
        self._fh = fh
        self._key = key
        self._shared = shared

    def close(self):
        try:
            self._fh.close()
        finally:
            if not self._shared:
                with _sidecar_guard:
                    _exclusive_sidecars.discard(self._key)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
        return False


class _NoopLock:
    """Returned by _locked_shared when this process already holds the
    exclusive sidecar lock: nothing to acquire, nothing to release."""

    __slots__ = ()

    def close(self):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def atomic_append_jsonl(path: str | Path, record: dict) -> dict:
    """Crash-atomic append of one JSONL record.

    Writes the full new file content to a tmp file, fsyncs it, then
    os.replace()s it over the target and fsyncs the directory. A SIGKILL
    at any point leaves the old file or the new file — never a torn
    partial line. Callers must hold an inter-process lock across
    read-modify-write (see _locked) to avoid lost updates.

    Parity boundary (wave-39 atomic-append-parity): the same rules as
    append_chained — floats are encoded {"$float": repr(f)} (LEDGER-FLOAT-1)
    and out-of-i64-range integers are rejected fail-closed (PL-REQ-019 /
    XIMPL-2) BEFORE serialization, so the non-chained path can no longer
    diverge from the Rust reference (canon::canonical). Existing bytes are
    never rewritten; readers stay migration-aware (raw floats and $float
    tags both decode via _decode_floats). Returns the record as written
    (normalized form).
    """
    import os
    path = Path(path)
    rec = _encode_floats(dict(record))
    _reject_out_of_range_ints(rec)
    data = (_canonical(rec) + "\n").encode("utf-8")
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
    return rec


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
    # Parity boundary (wave-37 pl-chained-parity-decisions): normalize BEFORE
    # hashing so no chained record can diverge from the Rust reference.
    # Floats -> {"$float": repr(f)} (LEDGER-FLOAT-1 policy, moved here from
    # ledger.record() so falsification.jsonl is covered too); out-of-i64-range
    # integers are rejected fail-closed (PL-REQ-019/XIMPL-2). Existing chained
    # bytes are untouched — verify_chain stays migration-aware.
    rec = _encode_floats(rec)
    _reject_out_of_range_ints(rec)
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

    C7C-001: the read runs under the sidecar LOCK_SH so a racing
    append_chained (LOCK_EX) cannot hand us a torn tail line.
    """
    path = Path(path)
    lock = _locked_shared(path)
    try:
        return _verify_chain_core(path)
    finally:
        lock.close()


def _verify_chain_core(path: Path) -> tuple[bool, int]:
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
    """Detail about a log's chain state (beyond the ok/bad verdict).

    Reads under the sidecar LOCK_SH (same C7C-001 rationale as
    verify_chain)."""
    path = Path(path)
    lock = _locked_shared(path)
    try:
        return _chain_info_core(path)
    finally:
        lock.close()


def _chain_info_core(path: Path) -> dict:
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
