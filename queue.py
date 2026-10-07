"""
Production queue — the governor drains real work, not synthetic tasks.

Each entry: task_id, objective, required_artifact, priority (P0-P5),
deadline, dependencies, estimated_size, required_capabilities,
authority_requirements, verification_requirements, resource_constraints,
classification (PRODUCTION > VERIFICATION > MAINTENANCE > CHARACTERIZATION
> EXPLORATION).
"""
from __future__ import annotations

import json
import sys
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
# queued -> dispatched -> executing -> completed | failed | expired
# ("blocked" retained for backward compat with existing rows.)
QUEUE_STATUSES = ("queued", "dispatched", "executing", "completed",
                  "failed", "expired", "blocked")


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


def drain(governor, limit: int = 10,
          deadline_seconds: int = 4 * 3600) -> list[dict]:
    """Governor drains the queue: for each task, govern -> record.
    RT-C7: every dispatched task gets a DispatchRecord (supervision) instead
    of a bare "dispatched" mark. Returns list of
    (task_id, chosen_source, decision_hash, dispatch_id).

    war-001-recovery: crash-idempotent. If a previous drain died between
    create_dispatch() and mark(), the dispatch record exists while the task
    is still "queued". Re-drain reuses the open dispatch instead of minting
    a duplicate — a task is never double-dispatched by recovery.
    """
    import governor as G
    import dispatch as D
    import recovery as R
    done = []
    for rec in pending()[:limit]:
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
                # Attach the decision hash to the dispatch's source decision.
                dsp.decision_hash = receipt.get("decision_hash", "")
                dispatch_id = dsp.dispatch_id
            mark(rec["task_id"], "dispatched",
                 receipt.get("decision_hash", ""))
            # Persist the dispatch id on the queue row (backward compatible:
            # old rows simply lack the key).
            recs = _load()
            for r in recs:
                if r["task_id"] == rec["task_id"]:
                    r["dispatch_id"] = dispatch_id
            _save(recs)
        else:
            mark(rec["task_id"], "blocked", "")
            dispatch_id = ""
        done.append({"task_id": rec["task_id"],
                     "chosen": d.chosen_source,
                     "strategy": d.strategy,
                     "reason": d.reason[:120],
                     "dispatch_id": dispatch_id})
    return done
