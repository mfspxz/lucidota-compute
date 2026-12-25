"""
Dispatch supervision protocol — closes RT-C7 (CRITICAL).

OperatorDispatch was an unsupervised handoff: the governor chose
local/lucidota-agent, execute() raised, and the worker proceeded with no
callback, no artifact check, no deadline. drain() marked tasks "dispatched"
before any work happened; nothing ever transitioned to completed/verified.

Now:
  - every operator dispatch creates a DispatchRecord (deadline, expected
    artifact, status machine: dispatched -> executing -> completed|failed,
    plus expired on deadline breach);
  - the worker MUST call complete_dispatch(dispatch_id, artifact_path,
    verification) on completion; the artifact is hashed and its existence
    verified — no artifact, no completion;
  - reconcile() scans for expired/stale dispatches, marks them, and files
    falsification records (this also partially closes RT-C15:
    dispatched != completed).

router.py is untouched: supervised_execute() is an opt-in wrapper.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
import uuid
from dataclasses import asdict, dataclass, field
from pathlib import Path

CDIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CDIR))

from integrity import atomic_append_jsonl, _locked as _integrity_lock, _decode_floats

DISPATCHES_PATH = CDIR / "dispatches.jsonl"

STATUSES = ("dispatched", "executing", "completed", "failed", "expired")

DEFAULT_DEADLINE_SECONDS = 4 * 3600
DEFAULT_STALE_HOURS = 24


def _now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


@dataclass
class DispatchRecord:
    dispatch_id: str
    decision_hash: str
    task_id: str
    source: str
    dispatched_at: float          # epoch
    deadline: float               # epoch
    expected_artifact: str = ""
    status: str = "dispatched"
    completed_at: float | None = None
    artifact_path: str = ""
    artifact_hash: str = ""
    verification: dict | None = None
    was_expired: bool = False

    def to_dict(self) -> dict:
        return asdict(self)


# ---------------------------------------------------------------- events

def _append_event_locked(event: str, dispatch_id: str, **kw) -> dict:
    """Append one event. Caller MUST hold the dispatches lock, so a
    fold-check-append sequence is one atomic transition (row 226:
    terminal transitions are CAS under this lock, not check-then-race)."""
    rec = {"event": event, "dispatch_id": dispatch_id,
           "at": _now_iso(), "epoch": time.time()}
    rec.update(kw)
    if "run_id" not in rec:
        # HIGH 2026-10-10 (run isolation): attribute lifecycle events
        # (executing/completed/failed) to the run that created the
        # dispatch, so the shared ledger stays attributable per run
        # without every caller threading run_id.
        try:
            st = _fold_state().get(dispatch_id) or {}
        except Exception:
            st = {}
        if st.get("run_id"):
            rec["run_id"] = st["run_id"]
    # Crash-atomic append (factory-fix-002 F1): tmp + fsync + rename.
    # A SIGKILL mid-append leaves the old file or the new file — never
    # a torn line, never a lost middle record.
    return atomic_append_jsonl(DISPATCHES_PATH, rec)


def _append_event(event: str, dispatch_id: str, **kw) -> dict:
    lock = _integrity_lock(DISPATCHES_PATH)
    try:
        return _append_event_locked(event, dispatch_id, **kw)
    finally:
        lock.close()


def _load_events() -> list[dict]:
    if not DISPATCHES_PATH.exists():
        return []
    out = []
    for line in DISPATCHES_PATH.read_text().splitlines():
        line = line.strip()
        if line:
            try:
                # Migration-aware read (wave-39 atomic-append-parity): new
                # records encode floats as {"$float": repr(f)} at the write
                # boundary; old bytes carry raw floats. _decode_floats is
                # dual-accept — both decode to native floats, so downstream
                # float arithmetic (staleness checks) keeps working.
                out.append(_decode_floats(json.loads(line)))
            except Exception:
                pass
    return out


def _fold_state() -> dict[str, dict]:
    """Fold the append-only event log into current per-dispatch state.

    Records without dispatch_id are foreign to the supervision log (e.g.
    the legacy trial-5 synthetic fold records sharing this file before
    fold-file separation) and are skipped: the fold is keyed on
    dispatch_id and cannot fold a record that lacks it. Skipping is
    fail-closed — a hard crash here would take down all supervision reads.
    """
    state: dict[str, dict] = {}
    for ev in _load_events():
        did = ev.get("dispatch_id")
        if not did:
            continue
        e = ev["event"]
        if e == "dispatched":
            state[did] = {
                "dispatch_id": did,
                "decision_hash": ev.get("decision_hash", ""),
                "task_id": ev.get("task_id", ""),
                "source": ev.get("source", ""),
                "dispatched_at": ev.get("epoch", 0),
                "deadline": ev.get("deadline", 0),
                "expected_artifact": ev.get("expected_artifact", ""),
                # HIGH 2026-10-10 (run isolation): keep the creating
                # run's id on the folded state so lifecycle events can
                # be attributed without every caller threading it.
                "run_id": ev.get("run_id", ""),
                "status": "dispatched",
                "completed_at": None,
                "artifact_path": "",
                "artifact_hash": "",
                "verification": None,
                "was_expired": False,
                "stale_flagged": False,
            }
        elif did in state:
            s = state[did]
            # Terminal states are sticky (row 226): a later event can
            # never resurrect or flip a completed/failed/expired
            # dispatch, even if a buggy or hostile writer appends one.
            if s["status"] in ("completed", "failed", "expired"):
                continue
            if e == "executing":
                if s["status"] in ("dispatched",):
                    s["status"] = "executing"
            elif e == "completed":
                s["status"] = "completed"
                s["completed_at"] = ev.get("epoch")
                s["artifact_path"] = ev.get("artifact_path", "")
                s["artifact_hash"] = ev.get("artifact_hash", "")
                s["verification"] = ev.get("verification")
                s["receipt_id"] = ev.get("receipt_id", "")
                s["late"] = ev.get("late", False)
            elif e == "failed":
                s["status"] = "failed"
                s["failure_reason"] = ev.get("reason", "")
            elif e == "expired":
                s["status"] = "expired"
                s["was_expired"] = True
            elif e == "stale_flagged":
                s["stale_flagged"] = True
    return state


def get_dispatch(dispatch_id: str) -> dict | None:
    return _fold_state().get(dispatch_id)


# ---------------------------------------------------------------- lifecycle

def _create_dispatch_locked(decision, task_id, expected_artifact,
                            deadline_seconds, source, run_id,
                            decision_hash="") -> DispatchRecord:
    """Append a dispatched event. Caller holds the dispatches lock."""
    now = time.time()
    rec = DispatchRecord(
        dispatch_id=f"dsp-{uuid.uuid4().hex[:12]}",
        decision_hash=decision_hash
        or getattr(decision, "decision_hash", "") or "",
        task_id=task_id,
        source=source or (getattr(decision, "chosen_source", "") or ""),
        dispatched_at=now,
        deadline=now + deadline_seconds,
        expected_artifact=expected_artifact,
    )
    _append_event_locked("dispatched", rec.dispatch_id,
                         decision_hash=rec.decision_hash, task_id=task_id,
                         source=rec.source, deadline=rec.deadline,
                         expected_artifact=expected_artifact, run_id=run_id)
    return rec


def open_dispatch_for(task_id: str) -> str | None:
    """Non-terminal dispatch id for task_id, or None (unlocked read;
    use create_dispatch_if_no_open for check-and-create)."""
    for s in _fold_state().values():
        if (s.get("task_id") == task_id
                and s.get("status") in ("dispatched", "executing")):
            return s["dispatch_id"]
    return None


def create_dispatch_if_no_open(decision, task_id: str,
                               expected_artifact: str = "",
                               deadline_seconds: int =
                               DEFAULT_DEADLINE_SECONDS,
                               source: str = "", run_id: str = "",
                               decision_hash: str = "",
                               ) -> tuple[str, bool]:
    """Atomic check-and-create (WAVE6): fold-check for an open
    dispatch for task_id and append a new one under ONE dispatches
    lock hold, so concurrent drains/recovery cannot both pass the
    check and mint duplicates. Returns (dispatch_id, created);
    created=False means the existing open dispatch was reused."""
    assert task_id, "create_dispatch_if_no_open requires task_id"
    lock = _integrity_lock(DISPATCHES_PATH)
    try:
        existing = open_dispatch_for(task_id)
        if existing is not None:
            st = get_dispatch(existing) or {}
            if time.time() > st.get("deadline", 0):
                # WAVE7 deadline/terminal: a past-deadline open
                # dispatch is expired, not reusable — expire it
                # terminally under the lock and mint a fresh one
                # instead of blocking the task until reconcile.
                _append_event_locked("expired", existing,
                                     deadline=st.get("deadline"))
            else:
                return existing, False
        rec = _create_dispatch_locked(
            decision, task_id, expected_artifact, deadline_seconds,
            source, run_id, decision_hash)
        return rec.dispatch_id, True
    finally:
        lock.close()


def create_dispatch(decision, task_id: str = "",
                    expected_artifact: str = "",
                    deadline_seconds: int = DEFAULT_DEADLINE_SECONDS,
                    source: str = "", run_id: str = "",
                    decision_hash: str = "") -> DispatchRecord:
    """Create a supervised dispatch. Called when the governor allocates work
    that a worker must complete asynchronously (operator dispatch).

    run_id: the pipeline run this dispatch belongs to (HIGH 2026-10-10,
    run isolation). The shared dispatches.jsonl is written by every
    concurrent driver; without run_id, records from two runs are
    attributable only by expected_artifact path parsing. Empty preserves
    legacy callers.
    """
    lock = _integrity_lock(DISPATCHES_PATH)
    try:
        return _create_dispatch_locked(
            decision, task_id, expected_artifact, deadline_seconds,
            source, run_id, decision_hash)
    finally:
        lock.close()


def _expire_if_past_deadline_locked(st: dict) -> bool:
    """WAVE7 deadline/terminal: deadline breach is a terminal
    transition, decided under the dispatches lock at the moment
    any lifecycle call touches the dispatch — not only when
    reconcile() happens to run. Returns True (and appends the
    terminal expired event) iff the dispatch was open and past
    deadline; the caller must then refuse its transition. A late
    completion can no longer win the race against expiry."""
    if st["status"] in ("dispatched", "executing") \
            and time.time() > st.get("deadline", 0):
        _append_event_locked("expired", st["dispatch_id"],
                             deadline=st.get("deadline"))
        return True
    return False


def mark_executing(dispatch_id: str) -> None:
    lock = _integrity_lock(DISPATCHES_PATH)
    try:
        st = get_dispatch(dispatch_id)
        if st is None:
            raise KeyError(f"unknown dispatch_id: {dispatch_id}")
        if _expire_if_past_deadline_locked(st):
            raise RuntimeError(
                f"dispatch {dispatch_id} past deadline: expired "
                "(terminal), cannot mark executing")
        if st["status"] not in ("dispatched",):
            raise RuntimeError(
                f"cannot mark executing from status {st['status']}")
        _append_event_locked("executing", dispatch_id)
    finally:
        lock.close()


def _check_verification(verification: dict | None) -> None:
    """Completion requires a verification record (row 226). Shape:
    non-empty dict; an explicit `verified` must be True; an explicit
    `violations` list must be empty. The pipeline worker's envelope
    verification ({envelope_id, envelope_sha256, prompt_ref,
    violations: []}) satisfies this; absent/empty/failed does not."""
    if not isinstance(verification, dict) or not verification:
        raise ValueError(
            "completion refused: verification record required")
    if "verified" in verification and verification["verified"] is not True:
        raise ValueError(
            "completion refused: verification.verified is not True")
    violations = verification.get("violations")
    if violations:
        raise ValueError(
            f"completion refused: verification violations: {violations!r}")


def complete_dispatch(dispatch_id: str, artifact_path: str,
                      verification: dict | None = None) -> dict:
    """
    The worker calls this on completion. Rules (row 226):
      - only a dispatched/executing dispatch can complete; completed,
        failed, and expired are terminal and refuse;
      - the artifact MUST exist, is hashed, and — when the dispatch
        declared an expected_artifact — must be that exact path;
      - a verification record is required (see _check_verification);
      - the receipt id is deterministic: sha256(dispatch_id, artifact
        hash), so a duplicate callback recomputes the same id instead
        of minting a second receipt identity.
    Check + append run under the dispatches lock: one atomic
    transition. Returns the completion receipt.
    """
    lock = _integrity_lock(DISPATCHES_PATH)
    try:
        st = get_dispatch(dispatch_id)
        if st is None:
            raise KeyError(f"unknown dispatch_id: {dispatch_id}")
        if _expire_if_past_deadline_locked(st):
            raise RuntimeError(
                f"dispatch {dispatch_id} past deadline: expired "
                "(terminal), late completion refused")
        if st["status"] not in ("dispatched", "executing"):
            raise RuntimeError(
                f"dispatch {dispatch_id} cannot complete from "
                f"terminal status {st['status']}")
        _check_verification(verification)
        p = Path(artifact_path)
        if not p.is_file():
            raise FileNotFoundError(
                f"completion refused: artifact does not exist: "
                f"{artifact_path}")
        expected = st.get("expected_artifact") or ""
        if expected and p.resolve() != Path(expected).resolve():
            raise ValueError(
                f"completion refused: artifact {artifact_path} does "
                f"not match expected_artifact {expected}")
        ahash = _sha256_file(p)
        # WAVE8 H3: hashing is unbounded; re-fence the deadline after
        # it, immediately before append, so a completion that crossed
        # the deadline while hashing expires instead of landing
        # late=False.
        if _expire_if_past_deadline_locked(st):
            raise RuntimeError(
                f"dispatch {dispatch_id} past deadline: expired "
                "(terminal), late completion refused")
        receipt_id = "dcpt-" + hashlib.sha256(
            f"{dispatch_id}\x00{ahash}".encode()).hexdigest()[:24]
        # Deadline already fenced above: completion here is on
        # time by construction. `late` retained in the event/receipt
        # shape for historical readers; it is always False now.
        late = False
        _append_event_locked("completed", dispatch_id,
                             artifact_path=str(p), artifact_hash=ahash,
                             verification=verification,
                             receipt_id=receipt_id, late=late)
        return {
            "receipt_id": receipt_id,
            "dispatch_id": dispatch_id,
            "task_id": st["task_id"],
            "artifact_path": str(p),
            "artifact_hash": ahash,
            "verification": verification,
            "late": late,
            "completed_at": _now_iso(),
            "status": "completed",
        }
    finally:
        lock.close()


def fail_dispatch(dispatch_id: str, reason: str) -> None:
    lock = _integrity_lock(DISPATCHES_PATH)
    try:
        st = get_dispatch(dispatch_id)
        if st is None:
            raise KeyError(f"unknown dispatch_id: {dispatch_id}")
        if _expire_if_past_deadline_locked(st):
            raise RuntimeError(
                f"dispatch {dispatch_id} past deadline: expired "
                "(terminal), cannot fail")
        if st["status"] not in ("dispatched", "executing"):
            raise RuntimeError(
                f"dispatch {dispatch_id} cannot fail from "
                f"terminal status {st['status']}")
        _append_event_locked("failed", dispatch_id, reason=reason)
    finally:
        lock.close()


def supervised_execute(decision, payload: dict,
                       expected_artifact: str = "",
                       deadline_seconds: int = DEFAULT_DEADLINE_SECONDS,
                       task_id: str = ""):
    """
    Opt-in wrapper around router.execute(). Non-operator sources execute
    normally. On OperatorDispatch, a DispatchRecord is created and attached
    to the re-raised exception (od.dispatch) so the worker can later call
    complete_dispatch(od.dispatch.dispatch_id, artifact_path, verification).
    router.py signatures are unchanged.
    """
    sys.path.insert(0, str(CDIR))
    import router
    try:
        return router.execute(decision, payload)
    except router.OperatorDispatch as od:
        rec = create_dispatch(
            decision,
            task_id=task_id or (getattr(decision.task_features, "extra",
                                        None) or {}).get("task_id", ""),
            expected_artifact=expected_artifact,
            deadline_seconds=deadline_seconds,
            source=getattr(decision, "chosen_source", "") or "")
        od.dispatch = rec  # type: ignore[attr-defined]
        raise


# ---------------------------------------------------------------- reconcile

def reconcile(now: float | None = None,
              stale_hours: float = DEFAULT_STALE_HOURS) -> dict:
    """
    Scan dispatch state. Past-deadline dispatches with no completion ->
    expired + falsification record. Dispatched/executing older than
    stale_hours with no completion -> flagged once (falsification record,
    MEDIUM). Returns the report.

    WAVE7: fold + terminal appends run under ONE dispatches lock
    hold, so reconcile cannot expire a dispatch that completed
    after an unlocked snapshot (or double-expire against a
    lifecycle call expiring it first). Falsification records are
    filed after the lock is released.
    """
    now = time.time() if now is None else now
    try:
        import court
    except Exception:
        court = None  # type: ignore
    expired, stale, filings = [], [], []
    lock = _integrity_lock(DISPATCHES_PATH)
    try:
        state = _fold_state()
        for did, s in state.items():
            if s["status"] in ("dispatched", "executing"):
                if now > s["deadline"]:
                    _append_event_locked("expired", did,
                                         deadline=s["deadline"])
                    expired.append(did)
                    filings.append(dict(
                        claim_id="dispatch-supervision",
                        attack_id=f"reconcile-expired-{did}",
                        attacker="lucidota/dispatch-reconcile",
                        method="deadline scan",
                        observed_result=(
                            f"dispatch {did} (task {s['task_id']}, source "
                            f"{s['source']}) past deadline with no completion; "
                            f"expected artifact: {s['expected_artifact'] or 'unspecified'}"),
                        severity="HIGH",
                        evidence=f"dispatches.jsonl event log; deadline "
                                 f"{s['deadline']}, now {now}"))
                elif (now - s["dispatched_at"] > stale_hours * 3600
                        and not s.get("stale_flagged")):
                    _append_event_locked(
                        "stale_flagged", did,
                        age_hours=round(
                            (now - s["dispatched_at"]) / 3600, 1))
                    stale.append(did)
                    filings.append(dict(
                        claim_id="dispatch-supervision",
                        attack_id=f"reconcile-stale-{did}",
                        attacker="lucidota/dispatch-reconcile",
                        method="staleness scan",
                        observed_result=(
                            f"dispatch {did} (task {s['task_id']}) in status "
                            f"{s['status']} for "
                            f"{round((now - s['dispatched_at']) / 3600, 1)}h "
                            f"with no completion"),
                        severity="MEDIUM",
                        evidence="dispatches.jsonl event log"))
    finally:
        lock.close()
    if court:
        for filing in filings:
            court.record_falsification(**filing)
    return {"expired": expired, "stale_flagged": stale,
            "checked": len(state), "at": _now_iso()}


if __name__ == "__main__":
    print("dispatches logged:", len(_load_events()))
    print("open dispatches:",
          sum(1 for s in _fold_state().values()
              if s["status"] in ("dispatched", "executing")))
