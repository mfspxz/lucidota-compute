"""PIPE-011 -- enforced canary dispatch gate, kill handling, reconcile.

Phase 2 of SPEC/11-migration.md: plan-enforced dispatch on EXACTLY ONE
narrow scope -- the synthetic harness's stream-slot dispatches
(PIPELINE_CANARY_SCOPE=synthetic:stream). 0 real provider calls: the
gate, the kill drill, and reconcile operate on synthetic fixtures and
the fake provider only.

Contract:
  * In the canary scope, a dispatch needs a live plan. An unplanned
    in-scope dispatch is REFUSED with a named error and a sealed
    receipt -- never silently allowed, never silently dropped.
  * Outside the scope the gate is observe-only (Phase-1 behavior).
  * PIPELINE_KILL=1 halts dispatch promptly. In-flight attempts fold to
    named terminal states (no zombies); the kill is sealed.
  * reconcile() proves every dispatched task reached a terminal fold
    state exactly once: zero lost, zero double-counted. The reconcile
    output is a sealed, chain-verified artifact.

Receipts use the campaign envelope (envelope.wrap / verify_chain) with
the same prev_hash-chained append discipline as shadow.py.
"""

from __future__ import annotations

import hashlib
import json
import os
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

try:
    from pipeline import flags as _flags
    from pipeline import shadow as _shadow
    from pipeline import synthetic_dispatch as _synth
    from pipeline.shadow import (_append_with_tail as _append_tail,
                                 _snapshot_lines as _snap_lines)
except ImportError:  # pytest in pipeline/: top-level module layout
    import flags as _flags
    import shadow as _shadow
    import synthetic_dispatch as _synth
    from shadow import (_append_with_tail as _append_tail,
                        _snapshot_lines as _snap_lines)
CDIR = Path(__file__).resolve().parent.parent
try:
    from pipeline import envelope as _envelope
except ImportError:
    try:
        import envelope as _envelope
    except ImportError:
        _envelope = None
if _envelope is None:
    # The envelope lives at compute/envelope.py (package sibling), not
    # inside pipeline/. Load it by path so this module seals correctly
    # regardless of sys.path layout; fail closed only if truly absent.
    try:
        import importlib.util as _ilu
        _epath = CDIR / "envelope.py"
        if _epath.is_file():
            _spec = _ilu.spec_from_file_location("_canary_envelope", _epath)
            _mod = _ilu.module_from_spec(_spec)
            _spec.loader.exec_module(_mod)
            _envelope = _mod
    except Exception:
        _envelope = None

GATE_RECEIPTS = CDIR / "pipeline-dispatch-gate.jsonl"
RECONCILE_OUT = CDIR / "pipeline-reconcile.jsonl"

ACTOR = "dispatch-gate"
GATE_SCHEMA = "dispatch-gate/1"
RECONCILE_SCHEMA = "dispatch-reconcile/1"
_GATE_EVENTS = ("REFUSED_UNPLANNED", "REFUSED_NO_PLAN", "KILL_OBSERVED")

CANARY_ENV = "PIPELINE_CANARY_SCOPE"
SCOPE_SYNTHETIC_STREAM = "synthetic:stream"

# Closed terminal vocabulary for the dispatch fold. reconcile() treats
# anything outside this set (including "started" and missing) as a
# lost/zombie task.
TERMINAL = ("completed", "refused_unplanned", "aborted_by_kill", "failed")


class DispatchError(ValueError):
    """Fail-closed gate/drill/reconcile error. Never a raw TypeError."""


class DispatchRefused(DispatchError):
    """An in-scope dispatch the plan does not cover. The refusal is
    sealed to the gate receipts BEFORE this is raised, so a refusal
    can never escape unrecorded."""

    def __init__(self, reason_code: str, receipt: dict | None = None):
        super().__init__(f"dispatch refused: {reason_code}")
        self.reason_code = reason_code
        self.receipt = receipt


class UnplannedDispatchRefused(DispatchRefused):
    """In-scope dispatch with no matching plan allocation."""


class NoPlanRefused(DispatchRefused):
    """In-scope dispatch attempted with no live plan (fail closed)."""


def _canon(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True)


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _ts(now_fn=None) -> str:
    if now_fn is not None:
        return now_fn()
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# --------------------
# Canary scope
# --------------------

def parse_scope(raw: str | None = None) -> dict | None:
    """Parse PIPELINE_CANARY_SCOPE. Unknown/missing -> None (no
    enforcement anywhere). Enforcement is opt-in per scope, never
    default-on."""
    if raw is None:
        raw = os.environ.get(CANARY_ENV, "")
    raw = str(raw).strip().lower()
    if raw == SCOPE_SYNTHETIC_STREAM:
        return {"kind": "synthetic", "target": "stream", "raw": raw}
    return None


def in_scope(request: dict, scope: dict | None) -> bool:
    """True when this dispatch request falls inside the canary scope."""
    if scope is None or not isinstance(request, dict):
        return False
    if scope["kind"] == "synthetic" and scope["target"] == "stream":
        return (request.get("source") == _synth.PROVIDER_ID
                and bool(request.get("slot_id")))
    return False


def _validate_request(request) -> dict:
    if not isinstance(request, dict):
        raise DispatchError(
            f"dispatch request must be a dict, got {type(request).__name__}")
    req = {k: str(request.get(k) or "")
           for k in ("task_id", "slot_id", "lane", "source")}
    # HIGH J-012: intent was structurally invisible to the gate --
    # _validate_request kept only identity keys, so a planned key with a
    # hostile payload (action: delete_everything) sailed through as
    # allowed. Preserve declared intent fields (when present and
    # string-shaped) so the gate -- and any future semantic check -- can
    # see what the request wants to do, not just who it claims to be.
    for k in ("action", "intent"):
        v = request.get(k)
        if isinstance(v, str) and v.strip():
            req[k] = v.strip()[:512]
    if not req["task_id"] and not req["slot_id"]:
        raise DispatchError("dispatch request needs task_id or slot_id")
    return req


def plan_keys(plan: dict | None) -> dict:
    """The plan's dispatchable key sets: stream slots and backlog ids.
    Mirrors compare_shadow's two-keyed matching (stream_slot keys the
    pacer stream; queue_task_id/task_id keys the backlog)."""
    stream, backlog = set(), set()
    for a in (plan or {}).get("allocations", []):
        if not isinstance(a, dict):
            continue
        slot = a.get("stream_slot") or ""
        if slot:
            stream.add(str(slot))
        else:
            key = a.get("queue_task_id") or a.get("task_id") or ""
            if key:
                backlog.add(str(key))
    return {"stream": stream, "backlog": backlog}


# --------------------
# Sealed gate receipts (envelope, prev_hash-chained)
# --------------------

def _seal(event: str, extra: dict, receipts_path, now_fn,
          status: str = "claimed") -> dict:
    if _envelope is None:
        raise DispatchError("envelope module unavailable -- cannot seal "
                            "gate receipt (fail closed)")
    path = Path(receipts_path) if receipts_path else GATE_RECEIPTS
    ts = _ts(now_fn)
    payload = {"schema": GATE_SCHEMA, "event": event, "ts": ts}
    payload.update(extra)

    def _build(prev: str) -> dict:
        claim = "dspgt-" + _sha(_canon(payload))[:12]
        return _envelope.wrap(ACTOR, claim, status, payload,
                              prev_hash=prev, ts=ts)

    return _append_tail(path, "seal", _build)


def verify_gate_receipts(receipts_path=None) -> dict:
    """Chain-verify the gate receipts file + payload schema. Fail
    closed: any corruption or schema violation raises."""
    if _envelope is None:
        raise DispatchError("envelope module unavailable")
    path = Path(receipts_path) if receipts_path else GATE_RECEIPTS
    lines = _snap_lines(path)
    if lines is None:
        return {"receipts": 0, "verified": True}
    envs = []
    for lineno, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line:
            continue
        try:
            env = json.loads(line)
        except (ValueError, RecursionError) as exc:
            raise DispatchError(
                f"corrupt gate receipt line {lineno}: {exc}")
        if not isinstance(env, dict):
            raise DispatchError(
                f"corrupt gate receipt line {lineno}: not an object")
        envs.append(env)
    _envelope.verify_chain(envs)
    for i, env in enumerate(envs):
        payload = env.get("payload") or {}
        if payload.get("schema") != GATE_SCHEMA:
            raise DispatchError(
                f"gate receipt {i}: wrong schema {payload.get('schema')!r}")
        if payload.get("event") not in _GATE_EVENTS:
            raise DispatchError(
                f"gate receipt {i}: unknown event {payload.get('event')!r}")
    return {"receipts": len(envs), "verified": True}


# --------------------
# The gate
# --------------------

def check(request: dict, *, plan: dict | None = None,
          plans_path=None, window_id: str = "",
          receipts_path=None, now_fn=None) -> dict:
    """Plan-enforced dispatch gate for the canary scope.

    Returns {"allowed": True, "mode": "observe"|"enforced", ...} for
    dispatches that may proceed. Raises DispatchRefused (sealed first)
    for in-scope dispatches the plan does not cover. Raises
    DispatchError for malformed requests.

    plan: explicit plan dict (seeded fixtures). When None, the latest
    plan for window_id is read from plans_path (engine path).
    """
    req = _validate_request(request)
    scope = parse_scope()
    if scope is None or not in_scope(req, scope):
        # Phase-1 behavior outside the canary scope: observe only.
        return {"allowed": True, "mode": "observe",
                "scope": (scope or {}).get("raw")}
    if plan is None:
        ppath = Path(plans_path) if plans_path else _shadow.PLANS_PATH
        plan = _shadow.latest_plan(plans_path=ppath, window_id=window_id)
    if plan is None:
        receipt = _seal("REFUSED_NO_PLAN",
                        {"window_id": window_id, "plan_id": "",
                         "key": req["slot_id"] or req["task_id"],
                         "lane": req["lane"], "reason_code": "NO_PLAN",
                         "scope": scope["raw"]},
                        receipts_path, now_fn)
        raise NoPlanRefused("NO_PLAN", receipt)
    keys = plan_keys(plan)
    key = req["slot_id"] or req["task_id"]
    pool = keys["stream"] if req["slot_id"] else keys["backlog"]
    if key in pool:
        return {"allowed": True, "mode": "enforced",
                "plan_id": str(plan.get("plan_id", "")), "key": key,
                "scope": scope["raw"]}
    receipt = _seal("REFUSED_UNPLANNED",
                    {"window_id": window_id,
                     "plan_id": str(plan.get("plan_id", "")),
                     "key": key, "lane": req["lane"],
                     "reason_code": "UNPLANNED_DISPATCH",
                     "scope": scope["raw"]},
                    receipts_path, now_fn)
    raise UnplannedDispatchRefused("UNPLANNED_DISPATCH", receipt)


# --------------------
# Kill handling
# --------------------

def kill_observed() -> bool:
    """True once PIPELINE_KILL=1 is set. Read at call time, never cached."""
    return _flags.killed()


def seal_kill(*, aborted_keys, receipts_path=None, now_fn=None,
              window_id: str = "") -> dict:
    """Seal the KILL_OBSERVED receipt naming every in-flight task that
    was folded to aborted_by_kill."""
    keys = sorted({str(k) for k in (aborted_keys or []) if k})
    return _seal("KILL_OBSERVED",
                 {"window_id": window_id, "mode": _flags.mode(),
                  "aborted_keys": keys, "aborted_count": len(keys)},
                 receipts_path, now_fn)


# --------------------
# Kill drill harness (deterministic, synthetic only)
# --------------------

def run_kill_drill(*, plan: dict, requests: list,
                   kill_after_started: int,
                   receipts_path, seed: int = 0,
                   slow_keys: tuple = (), now_fn=None) -> dict:
    """Run the PIPE-011 kill drill against a seeded fixture.

    The worker processes `requests` in order through check(): planned
    in-scope -> dispatched (synthetic execution); unplanned in-scope ->
    refused (sealed); out-of-scope -> observe dispatch. After
    `kill_after_started` dispatches START, the killer sets
    PIPELINE_KILL=1 (event-driven, so which tasks are in flight is
    deterministic). The worker observes the kill before starting any
    further dispatch; a task in flight when the kill lands folds to
    aborted_by_kill. Tasks in `slow_keys` sleep briefly mid-execution
    so the kill genuinely lands mid-flight.

    Returns the dispatch fold, kill timestamps, measured halt latency,
    and the receipts path. 0 provider calls. Env vars it touches are
    restored on exit.
    """
    if not isinstance(plan, dict) or not plan.get("plan_id"):
        raise DispatchError("run_kill_drill needs a plan with plan_id")
    requests = list(requests or [])
    if kill_after_started < 1:
        raise DispatchError("kill_after_started must be >= 1")
    slow = {str(k) for k in slow_keys}
    saved = {v: os.environ.get(v) for v in
             ("PIPELINE_KILL", "PIPELINE_MODE", CANARY_ENV)}
    os.environ["PIPELINE_MODE"] = "enforced"
    os.environ[CANARY_ENV] = SCOPE_SYNTHETIC_STREAM
    os.environ.pop("PIPELINE_KILL", None)

    fold: list = []
    flock = threading.Lock()
    started_ev = threading.Event()
    kill_box: dict = {}
    kill_sealed = {"done": False}
    worker_exc: list = []
    rpath = Path(receipts_path)
    wid = str(plan.get("window_id", ""))

    def _fold_append(rec: dict) -> None:
        with flock:
            fold.append(rec)

    def _started_count() -> int:
        with flock:
            return sum(1 for r in fold if r.get("started"))

    def _seal_kill_once() -> None:
        with flock:
            if kill_sealed["done"]:
                return
            kill_sealed["done"] = True
            aborted = [r["key"] for r in fold
                       if r.get("terminal") == "aborted_by_kill"]
        seal_kill(aborted_keys=aborted, receipts_path=rpath,
                  now_fn=now_fn, window_id=wid)

    def _worker() -> None:
        try:
            _work()
        except Exception as exc:  # noqa: BLE001 -- re-raised in main
            worker_exc.append(exc)

    def _work() -> None:
        for raw in requests:
            if kill_observed():
                _seal_kill_once()
                break
            try:
                dec = check(raw, plan=plan, receipts_path=rpath,
                            now_fn=now_fn)
            except DispatchRefused as exc:
                req = _validate_request(raw)
                _fold_append({"key": req["slot_id"] or req["task_id"],
                              "lane": req["lane"], "source": req["source"],
                              "mode": "enforced",
                              "terminal": "refused_unplanned",
                              "reason": exc.reason_code})
                continue
            req = _validate_request(raw)
            key = req["slot_id"] or req["task_id"]
            rec = {"key": key, "lane": req["lane"],
                   "source": req["source"], "mode": dec["mode"],
                   "terminal": "started", "started": True,
                   "start_m": time.monotonic()}
            _fold_append(rec)
            if _started_count() == kill_after_started:
                started_ev.set()
            # Synthetic execution: deterministic, 0 provider calls.
            # slow_keys sleep so the kill lands mid-flight.
            if key in slow:
                time.sleep(0.15)
            if kill_observed():
                rec["terminal"] = "aborted_by_kill"
            else:
                rec["terminal"] = "completed"
            rec["end_m"] = time.monotonic()
        # Belt and suspenders: nothing may stay "started".
        with flock:
            for r in fold:
                if r.get("terminal") == "started":
                    r["terminal"] = "aborted_by_kill"
                    r["end_m"] = time.monotonic()
        if kill_box.get("fired"):
            _seal_kill_once()

    def _killer() -> None:
        if not started_ev.wait(timeout=30):
            return
        os.environ["PIPELINE_KILL"] = "1"
        kill_box["fired"] = True
        kill_box["m"] = time.monotonic()
        kill_box["iso"] = _ts(now_fn)

    try:
        wt = threading.Thread(target=_worker, daemon=True)
        kt = threading.Thread(target=_killer, daemon=True)
        wt.start()
        kt.start()
        wt.join(timeout=60)
        kt.join(timeout=10)
    finally:
        for v, val in saved.items():
            if val is None:
                os.environ.pop(v, None)
            else:
                os.environ[v] = val

    if worker_exc:
        raise worker_exc[0]
    if not wt.is_alive() and not kill_box.get("fired"):
        raise DispatchError("kill drill misconfigured: the kill never "
                            "fired (kill_after_started beyond the "
                            "dispatchable requests?)")
    if wt.is_alive():
        raise DispatchError("kill drill worker did not finish")

    with flock:
        rows = [dict(r) for r in fold]
    kill_m = kill_box.get("m")
    ends = [r["end_m"] for r in rows if r.get("end_m") is not None]
    started_after = sum(1 for r in rows
                        if r.get("started") and r.get("start_m", 0) > kill_m)
    by_terminal: dict = {}
    for r in rows:
        by_terminal[r.get("terminal")] = \
            by_terminal.get(r.get("terminal"), 0) + 1
    return {"plan_id": str(plan.get("plan_id", "")),
            "window_id": wid,
            "fold": rows,
            "kill_iso": kill_box.get("iso"),
            "halt_latency_s": (max(ends) - kill_m) if ends else 0.0,
            "started_after_kill": started_after,
            "by_terminal": by_terminal,
            "receipts_path": str(rpath),
            "seed": seed}


# --------------------
# reconcile(): prove zero lost tasks
# --------------------

def reconcile(*, fold: list, plan: dict | None = None,
              receipts_path=None, out_path=None,
              now_fn=None) -> dict:
    """Prove every dispatched task reached a terminal fold state exactly
    once. Checks:

      * every fold record carries a terminal state from the closed
        TERMINAL vocabulary (anything else -- missing, "started",
        unknown -- is a lost/zombie task);
      * no key completed twice, and no key both refused and completed
        (double-count);
      * every enforced-mode completed key is in the plan (when a plan
        is given): an enforced dispatch outside the plan is a gate
        violation.

    Seals a RECONCILE artifact (status "established", prev_hash-chained,
    chain-verified on read-back) binding the fold digest, the counts,
    and the gate-receipt count. Returns the verdict + artifact.
    """
    if _envelope is None:
        raise DispatchError("envelope module unavailable -- cannot seal "
                            "reconcile artifact (fail closed)")
    rows = list(fold or [])
    keys = plan_keys(plan) if plan is not None else None
    planned_all = (keys["stream"] | keys["backlog"]) if keys else set()
    lost: list = []
    double: list = []
    unenforced: list = []
    seen_completed: set = set()
    counts = {"total": 0, "completed": 0, "refused_unplanned": 0,
              "aborted_by_kill": 0, "failed": 0}
    for rec in rows:
        if not isinstance(rec, dict):
            lost.append({"record": "non-dict"})
            continue
        counts["total"] += 1
        key = str(rec.get("slot_id") or rec.get("task_id")
                  or rec.get("key") or "")
        term = rec.get("terminal")
        if term not in TERMINAL:
            lost.append(key or {"record": rec})
            continue
        counts[term] = counts.get(term, 0) + 1
        if term == "completed":
            if key in seen_completed:
                double.append(key)
            else:
                seen_completed.add(key)
            if (keys is not None and rec.get("mode") == "enforced"
                    and key not in planned_all):
                unenforced.append(key)
        elif term == "refused_unplanned" and key in seen_completed:
            double.append(key + ":refused-after-completed")
    ok = not lost and not double and not unenforced
    fold_digest = _sha(_canon(rows))
    gate_info = (verify_gate_receipts(receipts_path)
                 if receipts_path else {"receipts": 0, "verified": True})
    ts = _ts(now_fn)
    payload = {"schema": RECONCILE_SCHEMA, "ts": ts,
               "plan_id": str((plan or {}).get("plan_id", "")),
               "fold_digest": fold_digest,
               "counts": counts,
               "lost": [str(x) for x in lost],
               "double_counted": [str(x) for x in double],
               "unenforced": [str(x) for x in unenforced],
               "gate_receipts": gate_info["receipts"],
               "ok": ok}
    opath = Path(out_path) if out_path else RECONCILE_OUT

    def _build(prev: str) -> dict:
        claim = "rcncl-" + _sha(_canon(payload))[:12]
        return _envelope.wrap(ACTOR, claim, "established", payload,
                              prev_hash=prev, ts=ts)

    artifact = _append_tail(opath, "seal", _build)
    # Chain-verify on read-back: the artifact is only returned proven.
    raw_lines = [ln for ln in opath.read_text(encoding="utf-8")
                 .splitlines() if ln.strip()]
    envs = [json.loads(ln) for ln in raw_lines]
    _envelope.verify_chain(envs)
    tail = envs[-1]
    if tail.get("seal") != artifact.get("seal"):
        raise DispatchError("reconcile artifact tail mismatch after seal")
    return {"ok": ok, "lost": lost, "double_counted": double,
            "unenforced": unenforced, "counts": counts,
            "fold_digest": fold_digest,
            "artifact": artifact, "artifact_path": str(opath)}
