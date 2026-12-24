"""
Production queue — the governor drains real work, not synthetic tasks.

Each entry: task_id, objective, required_artifact, priority (P0-P5),
deadline, dependencies, estimated_size, required_capabilities,
authority_requirements, verification_requirements, resource_constraints,
classification (PRODUCTION > VERIFICATION > MAINTENANCE > CHARACTERIZATION
> EXPLORATION).
"""
from __future__ import annotations

import fcntl
import json
import os
import sys
import threading
import time
import uuid
from pathlib import Path

CDIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CDIR))
from contracts import TaskFeatures
from errors import CorruptInput, InputWarning, dropped_count, load_jsonl

QUEUE_PATH = CDIR / "queue.jsonl"

# Latest warnings / dropped-line count from _load()/_load_detailed().
last_warnings: list[InputWarning] = []
last_dropped: int = 0

CLASS_RANK = {"PRODUCTION": 0, "VERIFICATION": 1, "MAINTENANCE": 2,
              "CHARACTERIZATION": 3, "EXPLORATION": 4}

# RT-C7/RT-C15: dispatched is not a terminal state. Valid statuses:
# queued -> claimed -> dispatched -> executing -> completed | failed
# | expired ("blocked" retained for backward compat with existing
# rows; "claimed" added by INX-010 — the CAS claim below is the only
# way out of "queued" in the drain path.)
QUEUE_STATUSES = ("queued", "claimed", "dispatched", "executing",
                  "completed", "failed", "expired", "blocked")


def add(objective: str, required_artifact: str = "",
        priority: str = "P2", classification: str = "PRODUCTION",
        task_class: str = "inference", input_size: int = 0,
        extra: dict | None = None) -> dict:
    assert priority in ("P0", "P1", "P2", "P3", "P4", "P5"), priority
    assert classification in CLASS_RANK, classification
    rec = {
        # RT-C16: uuid4-hex ids — ms-timestamp mod 1e8 collided under burst.
        "task_id": f"task-{uuid.uuid4().hex[:12]}",
        "objective": objective,
        "required_artifact": required_artifact,
        "priority": priority,
        "classification": classification,
        "task_class": task_class,
        "input_size": input_size,
        "extra": extra or {},
        "status": "queued",
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    with open(QUEUE_PATH, "a") as f:
        f.write(json.dumps(rec) + "\n")
    return rec


def _load_detailed() -> tuple[list[dict], list[InputWarning]]:
    """Canonical queue loader: returns (records, warnings).

    Policy (RT-C14):
    - Bad LINES -> skipped, counted, warned (existing behavior, now visible).
    - File-level corruption (undecodable bytes, unreadable) -> raise
      CorruptInput. A file we cannot decode at all is not "some bad lines".
    - MISSING file -> ([], [missing warning]). An empty queue is valid.
    """
    global last_warnings, last_dropped
    records, warnings = load_jsonl(QUEUE_PATH)
    last_warnings = warnings
    last_dropped = dropped_count(warnings)
    return records, warnings


def _load() -> list[dict]:
    """Backward-compatible loader. Warnings stashed on queue.last_warnings;
    dropped-line count on queue.last_dropped / dropped_line_count()."""
    records, _ = _load_detailed()
    return records


def dropped_line_count() -> int:
    """Bad-line count from the most recent _load()."""
    return last_dropped


def _save(recs: list[dict]) -> None:
    with open(QUEUE_PATH, "w") as f:
        for r in recs:
            f.write(json.dumps(r) + "\n")


def pending() -> list[dict]:
    """Queued tasks in drain order: classification, then priority."""
    recs = [r for r in _load() if r.get("status") == "queued"]
    recs.sort(key=lambda r: (CLASS_RANK[r["classification"]],
                             r["priority"], r["task_id"]))
    return recs


def to_features(rec: dict) -> TaskFeatures:
    extra = dict(rec.get("extra", {}))
    extra["priority"] = rec["priority"]
    extra["task_id"] = rec["task_id"]
    extra["classification"] = rec["classification"]
    return TaskFeatures(task_class=rec["task_class"],
                        input_size=rec["input_size"], extra=extra)


def mark(task_id: str, status: str, decision_hash: str = "") -> None:
    assert status in QUEUE_STATUSES, f"unknown queue status: {status}"
    recs = _load()
    for r in recs:
        if r["task_id"] == task_id:
            r["status"] = status
            if decision_hash:
                r["decision_hash"] = decision_hash
    _save(recs)


def claim(task_id: str, claimant: str) -> int | None:
    """CAS claim — org-030 ref-lease-queue adoption (INX-010).

    Mirrors ref-lease-queue's `Store::cas` + `LeaseQueue::claim`:
    the stored row is re-read under the queue file lock, and the
    queued -> claimed transition is written (with `version`
    bumped from the expected version to expected+1) IFF the row
    is still "queued" at that moment. Exactly one competing
    claimant can win a given row; every other claimant gets
    None and moves on. Returns the new version on a win.
    """
    lock_path = QUEUE_PATH.with_name(QUEUE_PATH.name + ".lock")
    with open(lock_path, "a") as lock_fh:
        fcntl.flock(lock_fh, fcntl.LOCK_EX)
        recs = _load()
        for r in recs:
            if r["task_id"] == task_id:
                if r.get("status") != "queued":
                    return None
                version = int(r.get("version", 0)) + 1
                r["status"] = "claimed"
                r["version"] = version
                r["claimed_by"] = claimant
                _save(recs)
                return version
        return None


def _locked_update(task_id: str, expect_status: str,
                   claimant: str | None, **fields) -> bool:
    """CAS-style row update under the queue lock: apply `fields` iff
    the row is still in `expect_status` — and, when `claimant` is
    given, still claimed by that claimant. `version` is the claim
    generation (bumped by claim() only), so it is left untouched."""
    lock_path = QUEUE_PATH.with_name(QUEUE_PATH.name + ".lock")
    with open(lock_path, "a") as lock_fh:
        fcntl.flock(lock_fh, fcntl.LOCK_EX)
        recs = _load()
        for r in recs:
            if r["task_id"] == task_id:
                if r.get("status") != expect_status:
                    return False
                if claimant is not None \
                        and r.get("claimed_by") != claimant:
                    return False
                r.update(fields)
                _save(recs)
                return True
        return False


def drain(governor, limit: int = 10,
          deadline_seconds: int = 4 * 3600) -> list[dict]:
    """Governor drains the queue: for each task, govern -> record.
    RT-C7: every dispatched task gets a DispatchRecord (supervision) instead
    of a bare "dispatched" mark. Returns list of
    (task_id, chosen_source, decision_hash, dispatch_id).

    war-001-recovery: crash-idempotent. If a previous drain died between
    create_dispatch() and the dispatched mark, the dispatch record exists
    while the task is still "claimed" (pre-INX-010: "queued"). The next
    drain completes such rows from the open dispatch instead of minting
    a duplicate — a task is never double-dispatched by recovery. A row
    claimed with NO open dispatch is left alone: its owner may still be
    governing, and there is no lease expiry to distinguish that from a
    crash before create_dispatch().

    INX-010: before governing, each candidate row is taken with
    the CAS claim above (org-030 ref-lease-queue semantics). A
    drain that loses the claim race skips the row — concurrent
    drains can no longer double-dispatch one queued item. If
    governing/dispatch raises in-process and no dispatch was
    created, the claim is released back to "queued" before the
    exception propagates, so a transient failure cannot strand
    the row in "claimed" forever.
    """
    import governor as G
    import dispatch as D
    import recovery as R
    claimant = f"drain-{os.getpid()}-{threading.get_ident()}"
    # Recovery completion: claimed rows that already have an open
    # dispatch (owner died after create_dispatch) are finished here.
    for rec in _load():
        if rec.get("status") == "claimed":
            open_id = R.open_dispatch_for(rec["task_id"])
            if open_id is not None:
                _locked_update(rec["task_id"], "claimed", None,
                               status="dispatched",
                               dispatch_id=open_id)
    done = []
    for rec in pending()[:limit]:
        if claim(rec["task_id"], claimant) is None:
            continue  # CAS lost: another drain owns this row now.
        try:
            g = G.govern(to_features(rec), proposer="queue")
            d = g["decision"]
            receipt = g.get("receipt", {}) or {}
            if d.chosen_source:
                dispatch_id = R.open_dispatch_for(rec["task_id"])
                if dispatch_id is None:
                    dsp = D.create_dispatch(
                        d,
                        task_id=rec["task_id"],
                        expected_artifact=rec.get("required_artifact", ""),
                        deadline_seconds=deadline_seconds,
                        source=d.chosen_source)
                    # Attach the decision hash to the dispatch's
                    # source decision.
                    dsp.decision_hash = receipt.get("decision_hash", "")
                    dispatch_id = dsp.dispatch_id
                # Status + dispatch_id + decision_hash in one locked
                # write (backward compatible: old rows lack the keys).
                _locked_update(
                    rec["task_id"], "claimed", claimant,
                    status="dispatched", dispatch_id=dispatch_id,
                    decision_hash=receipt.get("decision_hash", ""))
            else:
                _locked_update(rec["task_id"], "claimed", claimant,
                               status="blocked")
                dispatch_id = ""
        except BaseException:
            # Release the claim unless a dispatch already exists —
            # that row is completed by the recovery scan above.
            try:
                has_dispatch = R.open_dispatch_for(
                    rec["task_id"]) is not None
            except Exception:
                has_dispatch = True  # unknown: do not risk re-dispatch
            if not has_dispatch:
                _locked_update(rec["task_id"], "claimed", claimant,
                               status="queued", claimed_by="")
            raise
        done.append({"task_id": rec["task_id"],
                     "chosen": d.chosen_source,
                     "strategy": d.strategy,
                     "reason": d.reason[:120],
                     "dispatch_id": dispatch_id})
    return done
