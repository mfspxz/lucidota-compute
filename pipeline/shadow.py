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


def _tail_seal(path: Path, key: str) -> str:
    """Seal (or prev_hash) of the last record in a jsonl file; GENESIS."""
    lines = _snapshot_lines(Path(path))
    if lines is None:
        return "GENESIS"
    return _tail_from_lines(lines, key)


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
                view = memoryview(data)
                while view:
                    n = os.write(fd, view)
                    view = view[n:]
                os.fsync(fd)
            finally:
                fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)


def _append_with_tail(path: Path, key: str, build) -> dict:
    """Read the tail seal, build the record from it, append -- atomically.

    The whole read-tail -> build -> append sequence holds the thread
    lock and an exclusive advisory file lock, so concurrent writers
    cannot seal onto the same stale prev_hash (chain fork). `build`
    receives the tail seal/prev_hash and returns the record to append.
    Returns the built record.
    """
    path = Path(path)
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
                view = memoryview(data)
                while view:
                    n = os.write(fd, view)
                    view = view[n:]
                os.fsync(fd)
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
                      max_units: int = MAX_PLAN_UNITS) -> dict:
    """Build one per-cycle allocation plan. Evidence only; no dispatch.

    queue_records: list of queue records (opaque dicts; only task_id read
      here -- the full record is injected into each proposal as
      proposal["queue_record"], keyed by unit_ref).
    quota_observation: read-only snapshot of real bucket/budget state.
    govern_fn: proposal -> {"allowed", "governor_receipt_ref", ...}.
    Returns the plan record (also appended prev_hash-chained to plans_path).
    Allocator exceptions are recorded as allocator_crashes (Phase-1
    predicate (a) needs crash evidence, not silence). 0 provider calls.
    """
    ts = _ts(now_fn)
    all_recs = list(queue_records or [])
    recs = all_recs[:max_units]
    log_dir = Path(shadow_log_dir) if shadow_log_dir else SHADOW_DIR

    allocs: list = []
    refusals: list = []
    envs: list = []
    crashes = 0
    crash_detail = ""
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
            "tier": a.get("tier", 3),
            "unit_ref": a.get("unit_ref", ""),
            "provider": a.get("provider", ""),
            "model": a.get("model", ""),
            "reservation_id": a.get("reservation_id", ""),
            "governor_receipt_ref": a.get("governor_receipt_ref", ""),
            "decided_at": a.get("decided_at", ""),
        })

    plan = {
        "schema": PLAN_SCHEMA,
        "plan_id": f"shplan-{window_id or 'nowin'}-{cycle}",
        "window_id": window_id,
        "cycle": cycle,
        "mode": _flags.SHADOW,
        "ts": ts,
        "queue_observed": {"queued_total": len(all_recs),
                           "planned_units": len(envs),
                           "unique_task_ids": len(
                               {e["queue_task_id"] for e in envs})},
        "queued_ids": [str(r.get("task_id", "")) if isinstance(r, dict)
                       else "" for r in all_recs[:256]],
        "queued_ids_capped": len(all_recs) > 256,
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
                               dispatches_path: Path = DISPATCHES_PATH):
    """Actual dispatches from the dispatch.py fold: append-only events with
    task_id + source + ts. Returns (actuals, skipped_lines)."""
    return _read_actuals(dispatches_path, since_ts, _fold_row)


def _fold_row(rec: dict):
    if rec.get("event") != "dispatched":
        return None
    return {"task_id": str(rec.get("task_id", "")),
            "provider": str(rec.get("source", "")),
            "model": "",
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


def actuals_from_queue(prev_plan: dict, current_records: list) -> list:
    """Actual dispatches from queue status transitions: a task the plan saw
    as queued whose status is no longer "queued" was dispatched by the
    engine. Provider/model/ts are unknown here (the queue fold doesn't
    record them) -- the receipt payload carries evidence="queue-transition"
    so the basis is explicit, and ORDER_DIFF stays silent on these."""
    before = set(prev_plan.get("queued_ids", []))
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

    Unknowns stay unknown: PROVIDER_DIFF fires only when both sides name a
    provider; ORDER_DIFF only over actuals that carry real timestamps
    (queue-transition actuals have ts="" and are order-silent)."""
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
    per classified task. Returns the sealed receipts. 0 provider calls."""
    if _envelope is None:
        raise RuntimeError("shadow: envelope module unavailable -- "
                           "cannot seal receipts (fail closed)")
    allocs = plan.get("allocations", [])
    plan_order: list = []
    plan_map: dict = {}
    for a in allocs:
        key = a.get("queue_task_id") or a.get("task_id")
        if key and key not in plan_map:
            plan_order.append(key)
            plan_map[key] = a
    actual_ids: list = []
    actual_map: dict = {}
    for r in actual_dispatches or []:
        tid = r.get("task_id")
        if tid and tid not in actual_map:
            actual_ids.append(tid)
            actual_map[tid] = r

    ts = _ts(now_fn)
    cyc = plan.get("cycle") if cycle is None else cycle
    win = plan.get("window_id", "") if not window_id else window_id
    sealed = []
    for i, (tid, cls, planned, actual) in enumerate(
            _classify(plan_order, plan_map, actual_ids, actual_map)):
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

        def _seal_one(prev: str, _payload=payload, _i=i) -> dict:
            # Tail-read -> seal -> append is one locked critical
            # section: concurrent comparators cannot fork the chain.
            return _envelope.wrap(
                ACTOR, f"shdwrcpt-{win or 'nowin'}-{cyc}-{_i:04d}",
                "claimed", _payload, prev_hash=prev, ts=ts)

        env = _append_with_tail(Path(receipts_path), "seal", _seal_one)
        sealed.append(env)
    return sealed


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
