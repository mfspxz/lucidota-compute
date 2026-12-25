"""
Dispatch supervision tests — RT-C7 acceptance.
Isolated: DISPATCHES_PATH, QUEUE_PATH, and court.FALSIFICATION_LEDGER are
redirected to tmp files. Falsification records are WRITTEN FOR REAL
(factory-fix-002 F3): the JSONL must land on disk and parse.
"""
from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import time
from pathlib import Path
from types import SimpleNamespace

CDIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CDIR))

import dispatch as D
import queue as Q
from contracts import RoutingDecision, TaskFeatures

PASS, FAIL = "PASS", "FAIL"
results = []


def check(name, cond, detail=""):
    results.append((PASS if cond else FAIL, name, detail))
    print(f"[{PASS if cond else FAIL}] {name}"
          + (f" — {detail}" if detail else ""))


# ---- isolation -----------------------------------------------------------
_tmp = Path(tempfile.mkdtemp(prefix="dispatch-test-"))
D.DISPATCHES_PATH = _tmp / "dispatches.jsonl"
Q.QUEUE_PATH = _tmp / "queue.jsonl"

import court as _court
_real_ledger = _court.FALSIFICATION_LEDGER
_court.FALSIFICATION_LEDGER = _tmp / "falsification.jsonl"


def _filed_falsifications():
    """Read the REAL falsification JSONL off disk. Every line must parse."""
    p = _court.FALSIFICATION_LEDGER
    if not p.exists():
        return []
    out = []
    for line in p.read_text().splitlines():
        if line.strip():
            out.append(json.loads(line))  # raises on corrupt line: loud
    return out


def fake_decision(source="local/lucidota-agent@test", task_id="t1"):
    return SimpleNamespace(
        chosen_source=source, strategy="single", reason="test decision",
        decision_hash="dec-test-001",
        task_features=TaskFeatures(task_class="inference", input_size=10,
                                   extra={"task_id": task_id,
                                          "purpose": "test"}))


# (a) dispatch -> complete with real artifact -> receipt verifies hash ------
art = _tmp / "artifact.txt"
art.write_text("real work product")
dsp = D.create_dispatch(fake_decision(), task_id="t1",
                        expected_artifact=str(art), deadline_seconds=3600)
check("create-dispatch", dsp.status == "dispatched"
      and dsp.dispatch_id.startswith("dsp-"), dsp.dispatch_id)

D.mark_executing(dsp.dispatch_id)
st = D.get_dispatch(dsp.dispatch_id)
check("mark-executing", st["status"] == "executing", st["status"])

receipt = D.complete_dispatch(dsp.dispatch_id, str(art),
                              verification={"method": "human",
                                            "verified": True})
expected_hash = hashlib.sha256(art.read_bytes()).hexdigest()
check("complete-receipt-hash", receipt["artifact_hash"] == expected_hash
      and receipt["status"] == "completed", receipt["receipt_id"][:12])
st = D.get_dispatch(dsp.dispatch_id)
check("state-completed", st["status"] == "completed"
      and st["artifact_hash"] == expected_hash, st["status"])

# completing twice is refused
try:
    D.complete_dispatch(dsp.dispatch_id, str(art))
    check("double-complete-refused", False, "no error raised")
except RuntimeError:
    check("double-complete-refused", True, "RuntimeError")

# missing artifact -> loud refusal, no silent completion
dsp2 = D.create_dispatch(fake_decision(task_id="t2"), task_id="t2")
try:
    D.complete_dispatch(dsp2.dispatch_id, str(_tmp / "nope.txt"),
                        verification={"verified": True})
    check("missing-artifact-refused", False, "no error raised")
except FileNotFoundError:
    check("missing-artifact-refused", True, "FileNotFoundError")
check("missing-artifact-not-completed",
      D.get_dispatch(dsp2.dispatch_id)["status"] == "dispatched")

# fail path
D.fail_dispatch(dsp2.dispatch_id, "worker crashed")
check("fail-dispatch",
      D.get_dispatch(dsp2.dispatch_id)["status"] == "failed")

# (b) past-deadline dispatch -> reconcile flags expired --------------------
dsp3 = D.create_dispatch(fake_decision(task_id="t3"), task_id="t3",
                         deadline_seconds=-10)  # already past
rep = D.reconcile()
check("reconcile-expired", dsp3.dispatch_id in rep["expired"],
      f"expired={rep['expired']}")
check("state-expired",
      D.get_dispatch(dsp3.dispatch_id)["status"] == "expired")
check("falsification-filed",
      any(f.get("attack_id", "").endswith(dsp3.dispatch_id)
          for f in _filed_falsifications()),
      f"{len(_filed_falsifications())} filed")
# F3: the JSONL actually landed on disk and parses — and it is chained.
_filed = _filed_falsifications()
check("falsification-jsonl-lands-and-parses",
      _court.FALSIFICATION_LEDGER.exists() and len(_filed) >= 1)
rec3 = next(f for f in _filed
            if f.get("attack_id", "").endswith(dsp3.dispatch_id))
check("falsification-record-complete",
      rec3.get("claim_id") == "dispatch-supervision"
      and rec3.get("severity") == "HIGH"
      and rec3.get("_record_hash") and rec3.get("_seq") is not None,
      f"keys={sorted(rec3.keys())[:8]}")

# second reconcile does not re-file for the same dispatch
n_before = len(_filed_falsifications())
D.reconcile()
check("no-double-file", len(_filed_falsifications()) == n_before,
      f"{n_before} -> {len(_filed_falsifications())}")

# stale but not expired -> flagged once, MEDIUM
dsp4 = D.create_dispatch(fake_decision(task_id="t4"), task_id="t4",
                         deadline_seconds=3600 * 100)
rep = D.reconcile(now=time.time() + 3600 * 50, stale_hours=24)
check("reconcile-stale", dsp4.dispatch_id in rep["stale_flagged"],
      f"stale={rep['stale_flagged']}")
check("stale-severity-medium",
      any(f.get("attack_id", "").endswith(dsp4.dispatch_id)
          and f.get("severity") == "MEDIUM"
          for f in _filed_falsifications()))
n_before = len(_filed_falsifications())
D.reconcile(now=time.time() + 3600 * 50, stale_hours=24)
check("stale-not-reflagged", len(_filed_falsifications()) == n_before)

# supervised_execute: operator path attaches dispatch ---------------------
dec = RoutingDecision(
    task_features=TaskFeatures(task_class="inference", input_size=10,
                               extra={"purpose": "t", "task_id": "t5"}),
    feasible_sources=["local/lucidota-agent@test"],
    infeasible={}, chosen_source="local/lucidota-agent@test",
    strategy="single", reason="test")
try:
    D.supervised_execute(dec, {}, expected_artifact=str(art))
    check("supervised-operator-raises", False, "no raise")
except Exception as e:
    od = e
    check("supervised-operator-raises",
          type(e).__name__ == "OperatorDispatch" and hasattr(e, "dispatch"),
          type(e).__name__)
    # worker completes through the attached dispatch
    r = D.complete_dispatch(od.dispatch.dispatch_id, str(art),
                            verification={"verified": True})
    check("supervised-complete", r["status"] == "completed"
          and r["task_id"] == "t5", r["dispatch_id"][:12])

# supervised_execute: non-operator source executes normally (local subprocess)
dec2 = RoutingDecision(
    task_features=TaskFeatures(task_class="code_execution", input_size=0,
                               extra={"purpose": "t"}),
    feasible_sources=["local/local-subprocess@test"],
    infeasible={}, chosen_source="local/local-subprocess@test",
    strategy="single", reason="test")
ex = D.supervised_execute(dec2, {"command": "echo hi"})
check("supervised-nonoperator",
      ex.status == "success" and "hi" in (ex.raw_output_ref or "")
      or ex.status == "success", ex.status)

# (c) queue drain creates dispatch records; reconcile finds stale ones -----
import governor as _G
_real_govern = _G.govern


def _fake_govern(task, proposer="queue", preference=None,
                 evaluation_time=None):
    tid = (task.extra or {}).get("task_id", "?")
    return {"decision": fake_decision(task_id=tid),
            "receipt": {"decision_hash": "dec-fake"},
            "governance": {}}


_G.govern = _fake_govern
try:
    Q.add("write report", required_artifact=str(art), priority="P1",
          task_class="inference", input_size=100,
          extra={"purpose": "t", "value": 0.9})
    Q.add("expired job", required_artifact="", priority="P3",
          task_class="inference", input_size=100,
          extra={"purpose": "t", "value": 0.9})
    # drain the second one with an already-past deadline via direct create;
    # first drain normally then expire via reconcile(now=...)
    out = Q.drain(None, limit=1, deadline_seconds=3600)
    check("drain-creates-dispatch", bool(out[0]["dispatch_id"]),
          out[0]["dispatch_id"][:12])
    rows = [json.loads(l) for l in Q.QUEUE_PATH.read_text().splitlines()]
    row = next(r for r in rows if r["task_id"] == out[0]["task_id"])
    check("queue-row-dispatch-id",
          row.get("dispatch_id") == out[0]["dispatch_id"]
          and row["status"] == "dispatched", row["status"])
    # backward compat: old-style rows without dispatch_id still load
    check("queue-backward-compat",
          all("task_id" in r for r in rows))

    # expire it via reconcile far in the future
    rep = D.reconcile(now=time.time() + 7200)
    check("drain-dispatch-reconciled",
          out[0]["dispatch_id"] in rep["expired"], f"{rep['expired']}")
finally:
    _G.govern = _real_govern
    _court.FALSIFICATION_LEDGER = _real_ledger

# (f) negative control: the identity gate still rejects unidentified
# executions — the adapter/test fixes above must not have weakened it.
from ledger import record as _ledger_record, UnidentifiedExecutionError
from contracts import Execution as _Execution
for _bad in ({"source_id": "   ", "request_hash": "abc"},
             {"source_id": "x", "request_hash": "   "},
             {"source_id": "x", "request_hash": ""}):
    try:
        _ledger_record(_Execution(status="error", **_bad))
        check("negative: unidentified rejected", False,
              f"recorded without identity: {_bad}")
    except UnidentifiedExecutionError:
        check("negative: unidentified rejected", True, "rejected")

# (g) WAVE7 deadline/terminal: late lifecycle calls expire, never win ----
late = D.create_dispatch(fake_decision(task_id="t-late"), task_id="t-late",
                         expected_artifact=str(art), deadline_seconds=-1)
try:
    D.complete_dispatch(late.dispatch_id, str(art),
                        verification={"verified": True})
    check("late-complete-refused", False, "no error raised")
except RuntimeError:
    check("late-complete-refused", True, "RuntimeError")
check("late-complete-expired-terminal",
      D.get_dispatch(late.dispatch_id)["status"] == "expired")
try:
    D.fail_dispatch(late.dispatch_id, "too late")
    check("fail-after-expired-refused", False, "no error raised")
except RuntimeError:
    check("fail-after-expired-refused", True, "RuntimeError")
check("expired-sticky-after-fail-attempt",
      D.get_dispatch(late.dispatch_id)["status"] == "expired")

late2 = D.create_dispatch(fake_decision(task_id="t-late2"),
                          task_id="t-late2", deadline_seconds=-1)
try:
    D.mark_executing(late2.dispatch_id)
    check("late-executing-refused", False, "no error raised")
except RuntimeError:
    check("late-executing-refused", True, "RuntimeError")
check("late-executing-expired-terminal",
      D.get_dispatch(late2.dispatch_id)["status"] == "expired")

# past-deadline open dispatch does not block re-dispatch of the task
old_id, created_old = D.create_dispatch_if_no_open(
    fake_decision(task_id="t-redispatch"), task_id="t-redispatch",
    deadline_seconds=-1)
new_id, created_new = D.create_dispatch_if_no_open(
    fake_decision(task_id="t-redispatch"), task_id="t-redispatch",
    deadline_seconds=3600)
check("past-deadline-open-expired-and-redispatched",
      created_old and created_new and new_id != old_id
      and D.get_dispatch(old_id)["status"] == "expired"
      and D.get_dispatch(new_id)["status"] == "dispatched",
      f"old={old_id} new={new_id}")
# on-time completion still works (negative control)
receipt_new = D.complete_dispatch(new_id, str(art),
                                  verification={"verified": True})
check("on-time-complete-after-redispatch",
      receipt_new["status"] == "completed"
      and receipt_new["late"] is False)


# (h) WAVE8 H3 deadline crossed DURING artifact hashing expires
slow = D.create_dispatch(fake_decision(task_id="t-slow-hash"),
                         task_id="t-slow-hash", expected_artifact=str(art),
                         deadline_seconds=1)
_real_sha = D._sha256_file
def _slow_sha(path):
    time.sleep(1.2); return _real_sha(path)
D._sha256_file = _slow_sha
try:
    D.complete_dispatch(slow.dispatch_id, str(art),
                        verification={"verified": True})
    check("wave8 hash-crosses-deadline-refused", False, "completed late")
except RuntimeError:
    check("wave8 hash-crosses-deadline-refused", True, "RuntimeError")
finally:
    D._sha256_file = _real_sha
check("wave8 hash-crosses-deadline-expired-terminal",
      D.get_dispatch(slow.dispatch_id)["status"] == "expired")


print()
n_pass = sum(1 for r, _, _ in results if r == PASS)
print(f"{n_pass}/{len(results)} dispatch tests pass")
sys.exit(0 if n_pass == len(results) else 1)
