"""Product-hardening cycle 1: driver mode confusion + allocator input edges.

PH-C1-001 [MED]: --timeout-secs was parsed, validated, then silently
dropped -- dispatch always used the worker default. Now threaded
driver -> dispatch_plan -> run_unit -> create_dispatch(deadline_seconds).
PH-C1-002 [MED]: run_exec(None, ...) escaped raw AttributeError.
PH-C1-003 [MED]: reserve(pool, None) escaped raw AttributeError.
PH-C1-004 [MED]: reserve(<unhashable>, req) escaped raw TypeError.

0 provider calls: FakeAdapter / FakeDispatchClient only. Short test
names: the secret-scrub hook flags long high-entropy identifiers.
"""

from pathlib import Path

import pytest

import driver
from driver_dispatch import (
    FakeAdapter,
    FakeDispatchClient,
    build_envelope,
    dispatch_plan,
)
from worker import (
    WORKER_TIMEOUT_SECONDS,
    WorkerError,
    verify_receipt,
)
from allocate import QuotaCoordinator, seed_pools
from partition import group_related, partition_checklist
from workorder import parse_workorder, validate_parsed
from allocate import assign_tiered, schedule_order


WO_1GOAL = """Objective: Prove the timeout threading.

Development rules:
- Preserve existing work.
- Reuse the existing stack.
- Keep deterministic logic deterministic.
- Do not exceed assigned resource limits.

Goal 1 [implement]: Write the probe unit.
Done-When: probe unit yields one artifact
"""


def _prepare(text, tmp_path):
    pw, errors = parse_workorder(text, created_by="ph1")
    assert pw is not None, f"parse failed: {errors}"
    assert errors == []
    ok, verrs = validate_parsed(pw)
    assert ok, f"validate failed: {verrs}"
    pw_dict = pw.to_dict()
    t3_units = partition_checklist(pw_dict)
    bundles = group_related(pw_dict, t3_units)
    t3_envs = []
    for u in t3_units:
        e = dict(u)
        e["assignment_id"] = u["unit_id"]
        t3_envs.append(e)
    t2_envs = []
    for b in bundles:
        e = dict(b)
        e["assignment_id"] = b["bundle_id"]
        t2_envs.append(e)
    coord = QuotaCoordinator(log_path=tmp_path / "quota.jsonl")
    allocs = assign_tiered(
        t3_envs, t2_envs, None, coord.snapshot(),
        govern_fn=lambda p: {"allowed": True,
                             "governor_receipt_ref": "gov-ph1",
                             "reason_code": None},
        coordinator=coord)
    return {"allocs": allocs, "coord": coord}


def _one_alloc(tmp_path):
    prep = _prepare(WO_1GOAL, tmp_path)
    sched = schedule_order(prep["allocs"], {})
    assert len(sched) == 1, f"expected 1 alloc, got {len(sched)}"
    return sched[0]


class RecClient(FakeDispatchClient):
    """Records deadline_seconds reaching create_dispatch."""

    def __init__(self):
        super().__init__()
        self.deadlines = []

    def create_dispatch(self, decision, task_id="",
                        expected_artifact="", deadline_seconds=0,
                        source="", run_id=""):
        self.deadlines.append(deadline_seconds)
        return super().create_dispatch(
            decision, task_id=task_id,
            expected_artifact=expected_artifact,
            deadline_seconds=deadline_seconds, source=source,
            run_id=run_id)


# -- PH-C1-002: run_exec with None args -------------------------------

def test_ph1_run_exec_none_args():
    """PROPERTY: None args fail closed; no AttributeError escape"""
    rc = driver.run_exec(None, "shadow", Path("/tmp/x"), b"")
    assert rc == driver.EXIT_RUN_FAILED


# -- PH-C1-001: timeout threading -------------------------------------

def test_ph1_timeout_to_deadline(tmp_path):
    """CHANGE-DETECTION: pins timeout threading"""
    alloc = _one_alloc(tmp_path)
    tid = alloc["task_id"]
    envs = {tid: build_envelope(alloc)}
    dc = RecClient()
    recs = dispatch_plan([alloc], envs, FakeAdapter(), tmp_path / "run",
                         mode="live", dispatch_client=dc,
                         timeout_seconds=11)
    assert recs[0].terminal_state == "completed"
    assert dc.deadlines == [11]


def test_ph1_timeout_default(tmp_path):
    """CHANGE-DETECTION: pins default deadline"""
    alloc = _one_alloc(tmp_path)
    tid = alloc["task_id"]
    envs = {tid: build_envelope(alloc)}
    dc = RecClient()
    recs = dispatch_plan([alloc], envs, FakeAdapter(), tmp_path / "run",
                         mode="live", dispatch_client=dc)
    assert recs[0].terminal_state == "completed"
    assert dc.deadlines == [WORKER_TIMEOUT_SECONDS]


def test_ph1_timeout_bad_named(tmp_path):
    """MIXED: bad timeout erroring is a property; exact exception types are pins"""
    alloc = _one_alloc(tmp_path)
    tid = alloc["task_id"]
    envs = {tid: build_envelope(alloc)}
    dc = RecClient()
    with pytest.raises((ValueError, WorkerError)):
        dispatch_plan([alloc], envs, FakeAdapter(), tmp_path / "run",
                      mode="live", dispatch_client=dc,
                      timeout_seconds="7")
    with pytest.raises(WorkerError):
        dispatch_plan([alloc], envs, FakeAdapter(), tmp_path / "run",
                      mode="live", dispatch_client=dc,
                      timeout_seconds=0)


# -- PH-C1-003 / PH-C1-004: reserve input edges -----------------------

def _coord(tmp_path):
    pools = seed_pools()
    return QuotaCoordinator(pools["pools"],
                            log_path=tmp_path / "q.jsonl")


def test_ph1_reserve_none_req(tmp_path):
    """PROPERTY: None request refused; HARD_CONSTRAINT is vocabulary"""
    c = _coord(tmp_path)
    pid = next(iter(seed_pools()["pools"]))
    r = c.reserve(pid, None)
    assert r["refused"] is True
    assert r["reason_code"] == "HARD_CONSTRAINT"


def test_ph1_reserve_bad_pool(tmp_path):
    """PROPERTY: bad pool refused; UNAVAILABLE is vocabulary"""
    c = _coord(tmp_path)
    r = c.reserve(["nope"], {"task_id": "t", "units": 1})
    assert r["refused"] is True
    assert r["reason_code"] == "UNAVAILABLE"
    r2 = c.reserve(123, {"task_id": "t", "units": 1})
    assert r2["refused"] is True
    assert r2["reason_code"] == "UNAVAILABLE"
