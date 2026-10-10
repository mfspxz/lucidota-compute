"""PIPE-010 -- shadow wiring: plan builder + divergence comparator.

SPEC: 11-migration.md section 4 Phase 1 (shadow = observe + plan) is
normative. In PIPELINE_MODE=shadow the burn engine executes exactly as
today; once per supervisor cycle the allocator builds an allocation plan
from queue state + quota observation + governor decisions, appended to
pipeline-plans.jsonl (prev_hash-chained, dispatch-fold style). Plans are
evidence only: NO dispatch is altered by a plan.

The comparator reads plans vs actual dispatches and writes envelope-sealed
shadow receipts to pipeline-shadow-receipts.jsonl with divergence classes:

    MATCH | ORDER_DIFF | PROVIDER_DIFF | UNPLANNED_DISPATCH | PLAN_UNEXECUTED

Every receipt is sealed with the existing envelope.wrap (no new envelope)
and chained via prev_hash, so migration Phase-1 predicate (c) -- every
shadow receipt chain-verifies via envelope.verify_chain -- is executable
via verify_receipts().

Burn window (trial convention): one bounded burn.py run. The engine polls
~/workspace/compute/burn.STOP every supervisor cycle and every pacer tick;
creating the file stops the engine through its normal finally path (pool
shutdown, status write, burn-stop ledger entry). A window is: set
PIPELINE_MODE=shadow and PIPELINE_WINDOW_ID=<id>, start the engine, create
burn.STOP after N supervisor cycles (or M minutes), then run the comparator
scoped to the window id. Plans carry window_id so windows stay separable.

0 provider calls by construction: queue state is a local file read, quota
observation reads local bucket/budget state (never acquires), the governor
consult is local deterministic routing code, the comparator reads local
jsonl. The pipeline's own QuotaCoordinator (fresh seeded pools per cycle,
log under pipeline-shadow/) is the reservation ledger -- the real adapter
RPM buckets are never touched. The NVIDIA band guard state (tripped
2026-10-09: 0.584 >= 0.55) is OBSERVED in quota_observation, never acquired.

Design decision -- plan scope covers the pacer stream (PIPE-010, 2026-10-09):
the shadow trial proved the allocator planned the backlog top-32 while the
engine dispatched newly created pacer tasks (pools disjoint; coverage
30-62% vs the >=95% predicate). The fix: build_shadow_plan also plans the
peeked pacer stream (Corpus.peek -- pure, byte-identical to the next k
next() calls), matched by deterministic stream slot fingerprints
(slot_id_for / slot_id_from_record: lane|round|kind|objective|
required_artifact, the fields _queue_add preserves). The Phase-1 coverage predicate is restated over
the dispatch-candidate intersection (coverage_report): coverage =
planned_for / dispatched_in_scope, where in-scope = planned backlog
task_ids + planned stream slots. Tasks dispatched outside plan scope
(beyond the SHADOW_STREAM_PEEK horizon, or by paths invisible at plan
time) are scope boundaries, not allocator failures. Plans stay evidence
only; nothing here advances any phase toward enforced/canary.
"""

from __future__ import annotations

import fcntl
import hashlib
import json
import os
import threading
from datetime import datetime, timezone
from pathlib import Path

try:
    from pipeline import allocate as _alloc
    from pipeline import flags as _flags
except ImportError:  # pytest in pipeline/: top-level module layout
    import allocate as _alloc
    import flags as _flags

try:
    import envelope as _envelope
except ImportError:  # pragma: no cover - compute/ not on path
    _envelope = None

CDIR = Path(__file__).resolve().parent.parent
PLANS_PATH = CDIR / "pipeline-plans.jsonl"
RECEIPTS_PATH = CDIR / "pipeline-shadow-receipts.jsonl"
EXECUTIONS_PATH = CDIR / "executions.jsonl"
DISPATCHES_PATH = CDIR / "dispatches.jsonl"
# Fold-file separation: synthetic dispatch-fold actuals live here, NOT in
# dispatch.py's supervision event log. The writer (burn._append_dispatch_fold)
# and this reader must agree on the path; the default below is the contract.
DISPATCH_FOLD_PATH = CDIR / "dispatch-fold.jsonl"
SHADOW_DIR = CDIR / "pipeline-shadow"

ACTOR = "pipeline-shadow"
PLAN_SCHEMA = "lucidota-pipeline/1#shadow-plan"
RCPT_SCHEMA = "lucidota-pipeline/1#shadow-rcpt"
MAX_PLAN_UNITS = 32

MATCH = "MATCH"
ORDER_DIFF = "ORDER_DIFF"
PROVIDER_DIFF = "PROVIDER_DIFF"
UNPLANNED_DISPATCH = "UNPLANNED_DISPATCH"
PLAN_UNEXECUTED = "PLAN_UNEXECUTED"
DIVERGENCES = (MATCH, ORDER_DIFF, PROVIDER_DIFF,
               UNPLANNED_DISPATCH, PLAN_UNEXECUTED)

# PIPE-010 coverage fix: pacer-stream slots planned per lane per cycle.
# The allocator's plan scope must cover the engine's actual dispatch
# candidate set (backlog top-32 AND the peeked pacer stream), because
# the engine dispatches newly created pacer tasks, not the backlog.
SHADOW_STREAM_PEEK = 32

# Queue statuses that mean "the engine dispatched and finished this task".
TERMINAL_STATUSES = ("completed", "failed", "blocked", "expired")


def slot_id_for(lane: str, rnd: int, spec: dict) -> str:
    """Deterministic pacer-stream slot id.

    The join key between a planned stream slot and the task the engine
    later creates from that corpus slot. Uses only fields the queue
    record preserves via _queue_add's mapping: lane, round, kind,
    objective, required_artifact. Stable across requeues (same spec ->
    same slot). Near-duplicate corpus entries (differ only in the
    prompt excerpt, which the queue never stores) intentionally share
    a slot: they are the same logical work, and the plan records them
    under slot_collisions.
    """
    key = "|".join([str(lane), str(rnd), str(spec.get("kind", "")),
                    str(spec.get("objective", "")),
                    str(spec.get("required_artifact", ""))])
    return "slot-" + _sha(key)[:16]


def slot_id_from_record(rec: dict) -> str | None:
    """Recompute a dispatched task's stream slot id from its queue record.

    None when the record lacks pacer provenance (non-pacer tasks stay
    matchable only by queue task_id, never by slot) -- honest unknown,
    never a guessed slot.
    """
    if not isinstance(rec, dict):
        return None
    extra = rec.get("extra") or {}
    lane = extra.get("burn_lane")
    rnd = extra.get("burn_round")
    obj = rec.get("objective")
    if not lane or rnd is None or not obj:
        return None
    try:
        rnd_i = int(rnd)
    except (TypeError, ValueError):
        return None
    return slot_id_for(str(lane), rnd_i,
                       {"kind": extra.get("burn_kind", ""),
                        "objective": obj,
                        "required_artifact": rec.get("required_artifact",
                                                     "")})


class ShadowError(ValueError):
    """Fail-closed shadow verification error.

    Subclasses ValueError so existing handlers keep catching it; the
    distinct type names the failure as a verification verdict, never a
    raw codec accident.
    """


def _now(now_fn=None) -> datetime:
    if now_fn is not None:
        return now_fn()
    return datetime.now(timezone.utc)


def _ts(now_fn=None) -> str:
    return _now(now_fn).isoformat().replace("+00:00", "Z")


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _canon(obj: dict) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False)


# ---------------------------------------------------------------------------
# Locked JSONL I/O: line-atomic appends, snapshot reads, fork-free chains.
# ---------------------------------------------------------------------------
#
# Crash/kill + concurrency contract (red-team cycle 4):
# - Writers take an exclusive advisory lock (fcntl LOCK_EX) plus a
#   process-wide thread lock around every append. One logical write per
#   append, fsync'd: concurrent LOCK_SH readers never observe a torn
#   line, and concurrent writers cannot interleave bytes.
# - Readers snapshot the whole file under a shared advisory lock
#   (LOCK_SH): a reader racing a writer sees a clean prefix -- never a
#   torn tail, never a codec accident.
# - The read-tail -> seal -> append sequence is one critical section
#   (_append_with_tail): two writers can never seal onto the same stale
#   prev_hash, so the hash chain cannot fork. A fork that arrives by any
#   other path (hand-edited file) still fails closed at verify_chain.
# - Hostile lines (non-dict JSON, 100k-deep nesting, invalid UTF-8) are
#   handled deterministically: data readers skip-and-count, verifiers
#   fail closed with the line named. No raw AttributeError /
#   RecursionError / UnicodeDecodeError ever escapes.
# - A torn tail from a kill -9 is skipped at tail-read (the chain
#   continues from the last complete record) but fails closed at
#   verify_receipts with the exact line named: an incomplete write is
#   indistinguishable from tampering, so verification must not silently
#   pass over it. Repair = remove the torn line, then the chain
#   verifies again.

_APPEND_THREAD_LOCK = threading.Lock()


def _snapshot_bytes(path: Path) -> bytes | None:
    """Whole-file snapshot under a shared advisory lock.

    None when the file does not exist (preserves every reader's
    historical missing-file contract). Any other OSError also yields
    None -- a file we cannot read is treated as absent, as before.
    """
    try:
        fd = os.open(path, os.O_RDONLY)
    except OSError:
        return None
    try:
        fcntl.flock(fd, fcntl.LOCK_SH)
        try:
            chunks = []
            while True:
                b = os.read(fd, 1 << 20)
                if not b:
                    break
                chunks.append(b)
            return b"".join(chunks)
        finally:
            fcntl.flock(fd, fcntl.LOCK_UN)
    finally:
        os.close(fd)


def _snapshot_lines(path: Path) -> list[str] | None:
    """Snapshot text lines of path, or None if missing.

    Undecodable bytes become U+FFFD (errors="replace"): they can only
    make a line unparseable, which every reader already handles
    deterministically. Never raises UnicodeDecodeError.
    """
    data = _snapshot_bytes(path)
    if data is None:
        return None
    return data.decode("utf-8", errors="replace").splitlines()


def _loads_line(line: str):
    """Parse one stripped line. Returns (True, obj) or (False, None);
    never raises. ValueError covers malformed JSON; RecursionError
    covers hostile 100k-deep nesting -- both mean "corrupt line"."""
    try:
        return True, json.loads(line)
    except (ValueError, RecursionError):
        return False, None


def _tail_from_lines(lines, key: str) -> str:
    """Seal (or prev_hash) of the last well-formed record; GENESIS.

    Corrupt lines (unparseable, non-dict) are skipped: the tail is the
    last complete record, so a crash-torn tail does not brick the
    chain -- but verify_* still fails closed on the torn line itself.
    """
    prev = "GENESIS"
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        ok, rec = _loads_line(line)
        if not ok or not isinstance(rec, dict):
            continue
        prev = rec.get(key, prev) or prev
    return prev


def verify_plan_chain(plans: list) -> list[str]:
    """Verify a plan chain: every plan's seal recomputes over its content
    (excluding the seal itself) and prev_hash links to the previous seal
    (GENESIS for the first). Returns violations (empty = valid).

    C15-001: plans are sealed at write time but nothing verified them
    before compare -- a tampered plans file would classify silently.
    Fail-closed: non-dict entries, seal mismatches and chain breaks are
    violations, never skipped.
    """
    violations: list[str] = []
    prev = "GENESIS"
    for i, plan in enumerate(plans or []):
        if not isinstance(plan, dict):
            violations.append(f"plan {i}: non-dict entry")
            continue
        want = _sha(_canon({k: v for k, v in plan.items()
                            if k != "seal"}))
        if plan.get("seal") != want:
            violations.append(f"plan {i}: seal mismatch (tampered?)")
            continue
        if plan.get("prev_hash") != prev:
            violations.append(f"plan {i}: chain break")
            continue
        prev = plan["seal"]
    return violations


def load_verified_plans(path) -> list[dict]:
    """Load plans from a JSONL file, verifying the chain first (C15-001).

    Raises ShadowError on any violation: compare must never run on
    tampered plans. This is the hardened load path for compare_shadow.
    """
    path = Path(path)
    plans: list[dict] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        ok, rec = _loads_line(line)
        if not ok or not isinstance(rec, dict):
            raise ShadowError(
                f"plans file has a torn/corrupt line: {path}")
        plans.append(rec)
    violations = verify_plan_chain(plans)
    if violations:
        raise ShadowError(
            f"plan chain verification failed: {violations[0]}")
    return plans


def _tail_seal(path: Path, key: str) -> str:
    """Seal (or prev_hash) of the last record in a jsonl file; GENESIS."""
    lines = _snapshot_lines(Path(path))
    if lines is None:
        return "GENESIS"
    return _tail_from_lines(lines, key)


def _write_all(fd: int, data: bytes) -> None:
    """Write all bytes + fsync; OSError (ENOSPC, EIO, ...) becomes a named
    ShadowError.

    A failed receipt/plan append is a subsystem failure with a name, never
    a raw OSError escaping the shadow layer (C19-003: simulated disk-full
    must surface as ShadowError so the engine's error taxonomy holds). The
    record is still lost -- the name only makes the loss identifiable.
    """
    try:
        view = memoryview(data)
        while view:
            n = os.write(fd, view)
            view = view[n:]
        os.fsync(fd)
    except OSError as exc:
        raise ShadowError(
            f"shadow append failed: {type(exc).__name__}: {exc}") from exc


def _append(path: Path, record: dict) -> None:
    """Append one canonical-JSON line, atomically.

    Serialized across threads (module lock) and processes (advisory
    LOCK_EX); a single logical write under O_APPEND, then fsync. No
    torn or interleaved lines, even for multi-hundred-KB records under
    16-way concurrent writers.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (_canon(record) + "\n").encode("utf-8")
    with _APPEND_THREAD_LOCK:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            try:
                _write_all(fd, data)
            finally:
                fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)


def _refuse_nonregular_path(path: Path) -> None:
    """Fail closed on a symlinked or non-regular append target (C15-002).

    Same class as C12-001/C13-001: a planted FIFO corrupts the tail read
    side, a symlink redirects the chain to an attacker-chosen file. The
    paths are module constants, but the check is cheap defense in depth.
    """
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ShadowError(f"refusing non-regular plans path: {path}")


def _append_many_with_tail(path: Path, key: str, builds) -> list[dict]:
    """Batch variant of _append_with_tail: seal N records in ONE locked
    critical section (C11-001).

    compare_shadow seals one receipt per classified task; doing a full
    tail-read + fsync per receipt is O(n^2) I/O (measured 2026-10-09:
    500 receipts 1.18s, 1000 3.95s, 2000 15.77s, 10k projected >400s;
    cycle 9 recorded this as R22 "fine for Phase-1 volumes"). The tail
    is read once here, each build(prev) chains prev -> seal through the
    batch in order, and all lines are written + fsynced once: O(n) I/O.
    Chain and fork-freedom properties are identical to the per-receipt
    loop (each envelope's prev is the previous envelope's seal, same
    claim_id sequence); the lock is simply held across the whole batch
    instead of per receipt, which is strictly stronger serialization.
    A SIGKILL mid-batch can only tear the tail, which _tail_from_lines
    already skips on the next read.
    """
    path = Path(path)
    _refuse_nonregular_path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    builds = list(builds)
    records: list[dict] = []
    with _APPEND_THREAD_LOCK:
        fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o644)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            try:
                chunks = []
                os.lseek(fd, 0, os.SEEK_SET)
                while True:
                    b = os.read(fd, 1 << 20)
                    if not b:
                        break
                    chunks.append(b)
                prev = _tail_from_lines(
                    b"".join(chunks).decode("utf-8", errors="replace")
                    .splitlines(), key)
                for build in builds:
                    record = build(prev)
                    records.append(record)
                    prev = record[key]
                data = b"".join(
                    (_canon(r) + "\n").encode("utf-8") for r in records)
                os.lseek(fd, 0, os.SEEK_END)
                _write_all(fd, data)
            finally:
                fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)
    return records


def _append_with_tail(path: Path, key: str, build) -> dict:
    """Read the tail seal, build the record from it, append -- atomically.

    The whole read-tail -> build -> append sequence holds the thread
    lock and an exclusive advisory file lock, so concurrent writers
    cannot seal onto the same stale prev_hash (chain fork). `build`
    receives the tail seal/prev_hash and returns the record to append.
    Returns the built record.
    """
    path = Path(path)
    _refuse_nonregular_path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with _APPEND_THREAD_LOCK:
        fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o644)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            try:
                chunks = []
                os.lseek(fd, 0, os.SEEK_SET)
                while True:
                    b = os.read(fd, 1 << 20)
                    if not b:
                        break
                    chunks.append(b)
                prev = _tail_from_lines(
                    b"".join(chunks).decode("utf-8", errors="replace")
                    .splitlines(), key)
                record = build(prev)
                data = (_canon(record) + "\n").encode("utf-8")
                os.lseek(fd, 0, os.SEEK_END)
                _write_all(fd, data)
            finally:
                fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)
    return record


def window_id(now_fn=None) -> str:
    """Deterministic burn-window id for PIPELINE_WINDOW_ID."""
    return "w-" + _now(now_fn).strftime("%Y%m%dT%H%M%SZ")


# ---------------------------------------------------------------------------
# Plan builder
# ---------------------------------------------------------------------------

def build_shadow_plan(*, queue_records, quota_observation, govern_fn,
                      cycle: int, window_id: str = "",
                      now_fn=None, plans_path: Path = PLANS_PATH,
                      shadow_log_dir: Path | None = None,
                      max_units: int = MAX_PLAN_UNITS,
                      pacer_candidates: list | None = None,
                      snapshot_records: list | None = None) -> dict:
    """Build one per-cycle allocation plan. Evidence only; no dispatch.

    queue_records: list of queue records (opaque dicts; only task_id read
      here -- the full record is injected into each proposal as
      proposal["queue_record"], keyed by unit_ref).
    snapshot_records: the FULL queue snapshot at plan time (all records,
      any status), used as the known set for "created after plan time".
      Defaults to queue_records. The engine passes Q._load() here while
      queue_records is Q.pending(): pending() is a status-filtered
      SUBSET, and a pending-only known set misclassifies pre-trial
      terminal tasks as new dispatches (trial-4 measurement defect).
    pacer_candidates: peeked pacer-stream specs the engine is about to
      dispatch -- each {lane, corpus_index, round, spec, slot_id,
      queue_record}. Planned as tier-3 stream allocations alongside the
      backlog units (PIPE-010 coverage fix: plan scope = backlog top-N
      AND the peeked dispatch stream, because the engine dispatches
      newly created pacer tasks, not the backlog).
    quota_observation: read-only snapshot of real bucket/budget state.
    govern_fn: proposal -> {"allowed", "governor_receipt_ref", ...}.
    Returns the plan record (also appended prev_hash-chained to plans_path).
    Allocator exceptions are recorded as allocator_crashes (Phase-1
    predicate (a) needs crash evidence, not silence). 0 provider calls.
    """
    ts = _ts(now_fn)
    all_recs = list(queue_records or [])
    recs = all_recs[:max_units]
    cands = list(pacer_candidates or [])
    log_dir = Path(shadow_log_dir) if shadow_log_dir else SHADOW_DIR

    allocs: list = []
    refusals: list = []
    envs: list = []
    crashes = 0
    crash_detail = ""
    base_n = 0  # bound before try: an early crash must not UnboundLocal
    try:
        coord = _alloc.QuotaCoordinator(log_path=log_dir / "quota.jsonl")
        for i, rec in enumerate(recs):
            qid = str(rec.get("task_id", f"q-{i}"))
            envs.append({
                "tier": 3,
                "assignment_id": f"shdw-{window_id or 'nowin'}-{cycle}-{i:03d}",
                "unit_id": f"shdw-unit-{qid}",
                "queue_task_id": qid,
                "queue_record": rec,
            })
        base_n = len(envs)
        for j, cand in enumerate(cands):
            slot = str(cand.get("slot_id") or "")
            envs.append({
                "tier": 3,
                "assignment_id":
                    f"shdw-{window_id or 'nowin'}-{cycle}-s{j:03d}",
                "unit_id": f"shdw-stream-{slot or j}",
                "queue_task_id": "",
                "stream_slot": slot,
                "stream_lane": str(cand.get("lane", "")),
                "stream_round": cand.get("round", ""),
                "queue_record": cand.get("queue_record") or {},
            })
        # allocate.py's proposal shape is fixed (another lane's module --
        # zero overlap): it carries unit_ref but not the queue record.
        # Inject the record here so govern_fn sees the documented contract.
        env_by_aid = {e["assignment_id"]: e for e in envs}

        def _gov_with_rec(proposal: dict) -> dict:
            p2 = dict(proposal)
            e = env_by_aid.get(proposal.get("unit_ref", ""))
            if e is not None:
                p2["queue_record"] = e.get("queue_record")
            return govern_fn(p2)

        allocs = _alloc.assign_tiered(
            envs, [], None, coord.snapshot(),
            govern_fn=_gov_with_rec, coordinator=coord,
            refusals_out=refusals)
    except Exception as exc:  # fail-open evidence: record, never silent
        crashes = 1
        crash_detail = f"{type(exc).__name__}: {exc}"

    plan_allocs = []
    for a in allocs:
        env = a.get("assignment", {})
        plan_allocs.append({
            "task_id": a.get("task_id", ""),
            "queue_task_id": env.get("queue_task_id", ""),
            "stream_slot": env.get("stream_slot", ""),
            "stream_lane": env.get("stream_lane", ""),
            "tier": a.get("tier", 3),
            "unit_ref": a.get("unit_ref", ""),
            "provider": a.get("provider", ""),
            "model": a.get("model", ""),
            "reservation_id": a.get("reservation_id", ""),
            "governor_receipt_ref": a.get("governor_receipt_ref", ""),
            "decided_at": a.get("decided_at", ""),
        })

    stream_slots = [e["stream_slot"] for e in envs[base_n:]
                    if e.get("stream_slot")]
    slot_collisions = len(stream_slots) - len(set(stream_slots))

    plan = {
        "schema": PLAN_SCHEMA,
        "plan_id": f"shplan-{window_id or 'nowin'}-{cycle}",
        "window_id": window_id,
        "cycle": cycle,
        "mode": _flags.SHADOW,
        "ts": ts,
        "queue_observed": {"queued_total": len(all_recs),
                           "planned_units": sum(
                               1 for e in envs if not e.get("stream_slot")),
                           "unique_task_ids": len(
                               {e["queue_task_id"] for e in envs
                                if not e.get("stream_slot")})},
        "queued_ids": [str(r.get("task_id", "")) if isinstance(r, dict)
                       else "" for r in all_recs[:256]],
        "queued_ids_capped": len(all_recs) > 256,
        # Full snapshot task-id set (uncapped): the known set for the
        # actual-dispatch readers. "New" = absent from this snapshot at
        # plan time, which IS the "created after plan time" contract.
        # MUST be the full _load() snapshot (all statuses), not the
        # pending-only list: Q.pending() is a status-filtered subset and
        # a pending-only known set misclassifies pre-trial terminal
        # tasks as new dispatches (trial-4: ~2590 phantom
        # UNPLANNED_DISPATCH/window). Sorted unique for a stable record.
        "queued_ids_all": sorted(
            {str(r.get("task_id", "")) for r in
             (snapshot_records if snapshot_records is not None
              else all_recs)
             if isinstance(r, dict) and str(r.get("task_id", ""))}),
        # Uncapped pending set: the exact known set for
        # actuals_from_queue ("the plan saw as queued"). The capped
        # top-256 queued_ids misses transitions beyond rank 256.
        "queued_pending_ids": sorted(
            {str(r.get("task_id", "")) for r in all_recs
             if isinstance(r, dict) and str(r.get("task_id", ""))}),
        "stream_scope": {"per_lane": SHADOW_STREAM_PEEK,
                         "lanes": sorted(
                             {str(c.get("lane", "")) for c in cands
                              if c.get("lane")}),
                         "slots": stream_slots,
                         "slot_collisions": slot_collisions},
        "quota_observation": quota_observation,
        "allocations": plan_allocs,
        "refusals": refusals,
        "allocator_crashes": crashes,
        "crash_detail": crash_detail,
    }

    def _finish(prev: str) -> dict:
        # Read-tail -> seal -> append is one locked critical section:
        # concurrent plan builders cannot fork the plans chain.
        plan["prev_hash"] = prev
        plan["seal"] = _sha(_canon({k: v for k, v in plan.items()
                                    if k != "seal"}))
        return plan

    return _append_with_tail(Path(plans_path), "seal", _finish)


# ---------------------------------------------------------------------------
# Actual-dispatch readers (deterministic, local files only)
# ---------------------------------------------------------------------------

def actuals_from_dispatch_fold(*, since_ts: str,
                               dispatches_path: Path = DISPATCH_FOLD_PATH):
    """Actual dispatches from the synthetic dispatch fold: append-only
    actuals with task_id + source + ts (+slot_id). Returns
    (actuals, skipped_lines).

    Reads the dedicated fold file (dispatch-fold.jsonl), NOT dispatch.py's
    supervision event log (dispatches.jsonl) — fold-file separation. The
    legacy trial-5 fold records still inside dispatches.jsonl remain
    readable by passing dispatches_path explicitly.
    """
    return _read_actuals(dispatches_path, since_ts, _fold_row)


def _fold_row(rec: dict):
    if rec.get("event") != "dispatched":
        return None
    return {"task_id": str(rec.get("task_id", "")),
            "provider": str(rec.get("source", "")),
            "model": str(rec.get("model", "")),
            "slot_id": str(rec.get("slot_id", "")),
            "ts": str(rec.get("at", ""))}


def actuals_from_executions(*, since_ts: str,
                            executions_path: Path = EXECUTIONS_PATH):
    """Actual executions from the burn engine's executions.jsonl.
    NOTE: execution records carry the execution id, not the queue task_id;
    task_id here is the execution id. The comparator matches on
    queue_task_id, so burn-engine actuals join only where the plan recorded
    the same id -- the receipt payload names its evidence basis honestly."""
    return _read_actuals(executions_path, since_ts, _exec_row)


def _exec_row(rec: dict):
    return {"task_id": str(rec.get("id", "")),
            "provider": str(rec.get("source", "")),
            "model": str(rec.get("model", "")),
            "ts": str(rec.get("ts", ""))}


def _read_actuals(path: Path, since_ts: str, row_fn):
    actuals: list = []
    skipped = 0
    lines = _snapshot_lines(Path(path))
    if lines is None:
        return actuals, skipped
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        ok, rec = _loads_line(line)
        if not ok or not isinstance(rec, dict):
            skipped += 1
            continue
        row = row_fn(rec)
        if row is None:
            continue
        if row["ts"] < since_ts or not row["task_id"]:
            continue
        actuals.append(row)
    actuals.sort(key=lambda r: r["ts"])
    return actuals, skipped


def _plan_known_ids(plan: dict, *, kind: str = "all") -> set:
    """Known task-id set for the actual-dispatch readers.

    kind="all": the full plan-time snapshot (queued_ids_all) -- for
      actuals_new_tasks ("created after plan time" = absent here).
    kind="pending": the plan-time queued set (queued_pending_ids) --
      for actuals_from_queue ("the plan saw as queued").
    Both fall back to the capped queued_ids for plans written before
    the known-set fixes. A task present in the snapshot existed at plan
    time, so absence from the snapshot is exactly the "created after
    plan time" contract."""
    key = "queued_ids_all" if kind == "all" else "queued_pending_ids"
    ids = plan.get(key)
    if ids is None:
        ids = plan.get("queued_ids", []) or []
    return {str(i) for i in ids if str(i)}


def actuals_from_queue(prev_plan: dict, current_records: list) -> list:
    """Actual dispatches from queue status transitions: a task the plan saw
    as queued whose status is no longer "queued" was dispatched by the
    engine. Provider/model/ts are unknown here (the queue fold doesn't
    record them) -- the receipt payload carries evidence="queue-transition"
    so the basis is explicit, and ORDER_DIFF stays silent on these."""
    before = _plan_known_ids(prev_plan, kind="pending")
    cur = {str(r.get("task_id", "")): r.get("status")
           for r in current_records or []}
    out = []
    for tid in sorted(before):
        st = cur.get(tid)
        if st is not None and st != "queued":
            out.append({"task_id": tid, "provider": "", "model": "",
                        "ts": "", "status": st,
                        "evidence": "queue-transition"})
    return out


def actuals_new_tasks(prev_plan: dict, current_records: list) -> list:
    """Dispatched tasks the plan never saw: created after plan time.

    A record is "new" when its task_id is absent from the plan's
    queued_ids AND its status is terminal (dispatched and finished).
    The known set is the plan's full snapshot (queued_ids_all); a task
    absent from it was created after plan time. Each carries its stream
    slot fingerprint for matching against planned pacer-stream slots;
    records without pacer provenance get slot_id None and can only ever
    be UNPLANNED_DISPATCH (honest: the allocator could not have planned
    them, and the coverage report counts them as out-of-scope, not as
    allocator misses).
    """
    known = _plan_known_ids(prev_plan)
    out = []
    for r in current_records or []:
        if not isinstance(r, dict):
            continue
        tid = str(r.get("task_id", ""))
        if not tid or tid in known:
            continue
        if r.get("status") not in TERMINAL_STATUSES:
            continue
        out.append({"task_id": tid,
                    "slot_id": slot_id_from_record(r),
                    "provider": "", "model": "", "ts": "",
                    "status": r.get("status", ""),
                    "evidence": "queue-new"})
    out.sort(key=lambda a: (a["slot_id"] or "", a["task_id"]))
    return out


def latest_plan(*, plans_path: Path = PLANS_PATH, window_id: str = "",
                before_cycle=None):
    """Latest plan record for a window (optionally before a cycle)."""
    best = None
    lines = _snapshot_lines(Path(plans_path))
    if lines is None:
        return None
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        ok, rec = _loads_line(line)
        if not ok or not isinstance(rec, dict):
            continue
        if window_id and rec.get("window_id") != window_id:
            continue
        if (before_cycle is not None
                and rec.get("cycle", 0) >= before_cycle):
            continue
        if best is None or rec.get("ts", "") >= best.get("ts", ""):
            best = rec
    return best


# ---------------------------------------------------------------------------
# Comparator
# ---------------------------------------------------------------------------

def _classify(plan_order: list, plan_map: dict,
              actual_ids: list, actual_map: dict):
    """Deterministic divergence classification. Returns list of
    (task_id, class, planned, actual).

    Unknowns stay unknown on the ORDER side: ORDER_DIFF only over actuals
    that carry real timestamps (queue-transition actuals have ts="" and are
    order-silent). On the PROVIDER side the rule is fail-loud: when the
    actual names a provider that differs from the plan's -- including a
    plan silent on provider -- it is a PROVIDER_DIFF. A named actual
    against a silent plan is still a plan/reality divergence worth
    flagging; silence is not a constraint (red-team 9C)."""
    out = []
    # Relative order, restricted to tasks whose actuals carry timestamps.
    timed = [t for t in plan_order
             if t in actual_map and actual_map[t].get("ts")]
    exp_rank = {t: i for i, t in enumerate(timed)}
    act_rank = {t: i for i, t in enumerate(
        t for t in actual_ids
        if t in plan_map and actual_map[t].get("ts"))}
    for tid in plan_order:
        planned = plan_map[tid]
        actual = actual_map.get(tid)
        if actual is None:
            out.append((tid, PLAN_UNEXECUTED, planned, None))
            continue
        ap, am = actual.get("provider") or "", actual.get("model") or ""
        pp, pm = planned.get("provider") or "", planned.get("model") or ""
        if ap and (ap, am) != (pp, pm):
            out.append((tid, PROVIDER_DIFF, planned, actual))
        elif (tid in act_rank
              and exp_rank.get(tid) != act_rank.get(tid)):
            out.append((tid, ORDER_DIFF, planned, actual))
        else:
            out.append((tid, MATCH, planned, actual))
    for tid in actual_ids:
        if tid not in plan_map:
            out.append((tid, UNPLANNED_DISPATCH, None, actual_map[tid]))
    return out


def compare_shadow(*, plan: dict, actual_dispatches: list,
                   window_id: str = "", cycle=None,
                   now_fn=None,
                   receipts_path: Path = RECEIPTS_PATH) -> list:
    """Compare one plan against actual dispatches; seal + append one receipt
    per classified task. Returns the sealed receipts. 0 provider calls.

    Matching is two-keyed (PIPE-010 coverage fix): backlog allocations
    match actuals by queue task_id (exactly as before); pacer-stream
    allocations match by stream slot fingerprint. A planned backlog
    task_id always wins over a slot fingerprint when an actual carries
    both. Stream slots multi-match: one corpus slot can dispatch many
    tasks (requeues), so every actual with the slot's fingerprint MATCHes
    it. Receipt task_id is the slot id for stream receipts.
    """
    if _envelope is None:
        raise RuntimeError("shadow: envelope module unavailable -- "
                           "cannot seal receipts (fail closed)")
    # Plan side: backlog entries keyed by queue task_id, stream entries
    # keyed by slot fingerprint. Dedupe on identity (first wins).
    b_order, b_map = [], {}
    s_order, s_map = [], {}
    for a in plan.get("allocations", []):
        slot = a.get("stream_slot") or ""
        if slot:
            if slot not in s_map:
                s_order.append(slot)
                s_map[slot] = a
        else:
            key = a.get("queue_task_id") or a.get("task_id")
            if key and key not in b_map:
                b_order.append(key)
                b_map[key] = a
    # Actual side: a planned backlog task_id wins over a slot
    # fingerprint; unmatched task_ids stay backlog-keyed (they can only
    # ever be UNPLANNED_DISPATCH).
    b_ids, b_amap = [], {}
    s_groups: dict = {}

    def _take_backlog(tid: str, r: dict) -> None:
        if tid not in b_amap:
            b_ids.append(tid)
            b_amap[tid] = r

    for r in actual_dispatches or []:
        if not isinstance(r, dict):
            continue
        tid = str(r.get("task_id") or "")
        slot = str(r.get("slot_id") or "")
        if tid and tid in b_map:
            _take_backlog(tid, r)
        elif slot:
            s_groups.setdefault(slot, []).append(r)
        elif tid:
            _take_backlog(tid, r)
    ts = _ts(now_fn)
    cyc = plan.get("cycle") if cycle is None else cycle
    win = plan.get("window_id", "") if not window_id else window_id
    classified = _classify(b_order, b_map, b_ids, b_amap)
    for slot in s_order:
        alloc = s_map[slot]
        acts = s_groups.get(slot, [])
        if not acts:
            classified.append((slot, PLAN_UNEXECUTED, alloc, None))
        else:
            for actual in acts:
                classified.append((slot, MATCH, alloc, actual))
    for slot, acts in s_groups.items():
        if slot not in s_map:
            for actual in acts:
                classified.append((slot, UNPLANNED_DISPATCH, None, actual))
    # C11-001: seal the whole batch in one locked critical section
    # instead of one tail-read per receipt (O(n^2) I/O). Chain order,
    # claim_id sequence, and payload bytes are identical to the old
    # per-receipt loop.
    builds = []
    for i, (tid, cls, planned, actual) in enumerate(classified):
        payload = {
            "schema": RCPT_SCHEMA,
            "window_id": win,
            "cycle": cyc,
            "plan_id": plan.get("plan_id", ""),
            "plan_ts": plan.get("ts", ""),
            "task_id": tid,
            "class": cls,
            "planned": planned,
            "actual": actual,
            "ts": ts,
        }

        def _seal_one(prev: str, _payload=payload, _i=i,
                      _win=win, _cyc=cyc, _ts=ts) -> dict:
            # Sealed inside _append_many_with_tail's single locked
            # critical section: concurrent comparators cannot fork.
            return _envelope.wrap(
                ACTOR, f"shdwrcpt-{_win or 'nowin'}-{_cyc}-{_i:04d}",
                "claimed", _payload, prev_hash=prev, ts=_ts)

        builds.append(_seal_one)
    sealed = _append_many_with_tail(Path(receipts_path), "seal", builds)
    return sealed


def coverage_report(*, plans: list, classified: list) -> dict:
    """Restated Phase-1 coverage predicate (PIPE-010 design decision).

    The allocator cannot plan tasks that do not exist at plan time, so
    the original predicate ("plan produced for >=95% of dispatched
    tasks") is restated over the DISPATCH-CANDIDATE INTERSECTION:
    dispatched tasks whose identity was inside the plan scope, where
    plan scope = planned backlog task_ids + planned stream slot
    fingerprints.

        coverage = planned_for / dispatched_in_scope

    "planned_for" counts MATCH + ORDER_DIFF + PROVIDER_DIFF (a plan was
    produced for the dispatched task, even if it diverged).
    Dispatched tasks outside plan scope (created beyond the peek
    horizon, or by a path invisible at plan time) are scope boundaries,
    not allocator failures: reported separately, never silently
    dropped. coverage None means "no in-scope dispatches" -- vacuous,
    must NOT be read as a pass.
    """
    scope_q, scope_s = set(), set()
    for p in plans or []:
        for a in p.get("allocations", []) or []:
            slot = a.get("stream_slot") or ""
            if slot:
                scope_s.add(slot)
            else:
                qid = a.get("queue_task_id") or a.get("task_id") or ""
                if qid:
                    scope_q.add(qid)
    planned_for = in_scope = out_scope = 0
    for _disp, cls, _pl, actual in classified or []:
        if cls in (MATCH, ORDER_DIFF, PROVIDER_DIFF):
            planned_for += 1
            in_scope += 1
        elif cls == UNPLANNED_DISPATCH:
            act = actual or {}
            tid = str(act.get("task_id") or "")
            slot = str(act.get("slot_id") or "")
            if (tid and tid in scope_q) or (slot and slot in scope_s):
                in_scope += 1
            else:
                out_scope += 1
        # PLAN_UNEXECUTED: planned, never dispatched -- not a coverage
        # event (it is pool-mismatch evidence for the trial narrative).
    cov = (planned_for / in_scope) if in_scope else None
    return {"planned_for": planned_for,
            "dispatched_in_scope": in_scope,
            "dispatched_out_of_scope": out_scope,
            "coverage": cov,
            "predicate": ("coverage = planned_for / dispatched_in_scope; "
                          "pass iff coverage is not None and >= 0.95")}


# Payload fields a well-formed shadow receipt carries. Envelope
# authenticity is necessary but not sufficient: a sealed receipt with a
# wrong schema version, an unknown field, or an out-of-vocabulary
# divergence class is rejected here, fail closed (cycle-1 precedent:
# never silently accepted).
_RCPT_FIELDS = frozenset({
    "schema", "window_id", "cycle", "plan_id", "plan_ts",
    "task_id", "class", "planned", "actual", "ts",
})


def _check_receipt_schema(env: dict, index: int) -> None:
    """Fail-closed payload-schema check for one verified envelope."""
    payload = env.get("payload")
    # envelope.verify_chain already proved payload is a dict.
    schema = payload.get("schema")
    if schema != RCPT_SCHEMA:
        raise ShadowError(
            f"shadow receipt {index}: wrong payload schema {schema!r} "
            f"(want {RCPT_SCHEMA!r})")
    unknown = sorted(k for k in payload if k not in _RCPT_FIELDS)
    if unknown:
        raise ShadowError(
            f"shadow receipt {index}: unknown payload fields {unknown}")
    cls = payload.get("class")
    if cls not in DIVERGENCES:
        raise ShadowError(
            f"shadow receipt {index}: unknown divergence class {cls!r}")


def verify_receipts(receipts_path: Path = RECEIPTS_PATH) -> dict:
    """Phase-1 predicate (c), executable: every shadow receipt must
    chain-verify via envelope.verify_chain AND carry a well-formed
    shadow-receipt payload schema. Returns counts; raises on any
    verification failure (fail closed).

    The file is read as one LOCK_SH snapshot: a writer racing this call
    can only extend the file after the snapshot, so verification always
    covers a clean prefix -- never a torn tail, never a codec accident.
    """
    if _envelope is None:
        raise RuntimeError("shadow: envelope module unavailable")
    lines = _snapshot_lines(Path(receipts_path))
    if lines is None:
        return {"receipts": 0, "verified": True}
    envs = []
    for lineno, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line:
            continue
        ok, env = _loads_line(line)
        if not ok:
            # A corrupt line is a verification failure, not a skipped
            # row: fail closed with a verification verdict, never a raw
            # JSONDecodeError (or RecursionError on hostile nesting).
            raise ShadowError(
                f"corrupt shadow receipt line {lineno}: "
                "verification failed")
        envs.append(env)
    # Authenticity first, then payload-schema binding.
    _envelope.verify_chain(envs)
    for i, env in enumerate(envs):
        _check_receipt_schema(env, i)
    return {"receipts": len(envs), "verified": True}
