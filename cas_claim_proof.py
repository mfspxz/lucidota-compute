"""
INX-010 proof — org-030 ref-lease-queue CAS claim in the pipeline
dispatch path (queue.drain).

16 threads race to drain a queue holding exactly 1 item. The CAS
claim (queue.claim) must admit exactly one winner: exactly one
drain returns the task, exactly one DispatchRecord is created,
and the queue row ends "dispatched" with version 1.

Isolated: QUEUE_PATH / DISPATCHES_PATH / FALSIFICATION_LEDGER are
redirected to a tmp dir, governor.govern is faked (same pattern
as dispatch_tests.py). Exit 0 iff exactly-one-winner holds.
"""
from __future__ import annotations

import json
import sys
import tempfile
import threading
from pathlib import Path
from types import SimpleNamespace

CDIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CDIR))

import dispatch as D
import queue as Q
from contracts import TaskFeatures

_tmp = Path(tempfile.mkdtemp(prefix="cas-claim-proof-"))
D.DISPATCHES_PATH = _tmp / "dispatches.jsonl"
Q.QUEUE_PATH = _tmp / "queue.jsonl"

import court as _court
_court.FALSIFICATION_LEDGER = _tmp / "falsification.jsonl"

import governor as _G


def fake_decision(task_id="t1"):
    return SimpleNamespace(
        chosen_source="local/lucidota-agent@test", strategy="single",
        reason="proof decision", decision_hash="dec-proof-001",
        task_features=TaskFeatures(task_class="inference", input_size=10,
                                   extra={"task_id": task_id,
                                          "purpose": "proof"}))


def _fake_govern(task, proposer="queue", preference=None,
                 evaluation_time=None):
    tid = (task.extra or {}).get("task_id", "?")
    return {"decision": fake_decision(task_id=tid),
            "receipt": {"decision_hash": "dec-proof"},
            "governance": {}}


_G.govern = _fake_govern

rec = Q.add("the one item", required_artifact="", priority="P1",
            task_class="inference", input_size=10,
            extra={"purpose": "proof", "value": 0.9})
task_id = rec["task_id"]

results: list[list[dict]] = []
errors: list[str] = []
barrier = threading.Barrier(16)


def worker():
    try:
        barrier.wait(timeout=30)
        results.append(Q.drain(None, limit=1, deadline_seconds=3600))
    except Exception as e:  # loud, counted below
        errors.append(f"{type(e).__name__}: {e}")


threads = [threading.Thread(target=worker) for _ in range(16)]
for t in threads:
    t.start()
for t in threads:
    t.join(timeout=120)

winners = [r for r in results if r and r[0].get("dispatch_id")]
rows = [json.loads(l) for l in Q.QUEUE_PATH.read_text().splitlines()]
row = next(r for r in rows if r["task_id"] == task_id)
dispatches = []
if D.DISPATCHES_PATH.exists():
    dispatches = [json.loads(l) for l in
                  D.DISPATCHES_PATH.read_text().splitlines() if l.strip()]

print(f"threads finished: {len(results)}/16, errors: {errors}")
print(f"winning drains: {len(winners)}")
print(f"dispatch records for the item: "
      f"{sum(1 for d in dispatches if d.get('task_id') == task_id)}")
print(f"queue row: status={row['status']} version={row.get('version')} "
      f"claimed_by={row.get('claimed_by')} dispatch_id={row.get('dispatch_id')}")

ok = (len(errors) == 0 and len(winners) == 1
      and sum(1 for d in dispatches if d.get("task_id") == task_id) == 1
      and row["status"] == "dispatched" and row.get("version") == 1)
print("EXACTLY-ONE-WINNER:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
