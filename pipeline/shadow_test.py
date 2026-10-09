"""PIPE-010 -- shadow wiring tests. 0 provider calls.

Covers: plan builder (chained append, bounded units, crash evidence),
divergence comparator (all five classes), envelope-sealed receipts with
verify_chain, and the actual-dispatch readers. Short names: the
secret-scrub pre-commit hook flags long high-entropy identifiers.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import shadow  # noqa: E402
import envelope as _env  # noqa: E402


def _recs(n, prefix="t"):
    return [{"task_id": f"{prefix}-{i:03d}",
             "task_class": "audit", "input_size": 10}
            for i in range(n)]


def _allow(proposal):
    return {"allowed": True, "governor_receipt_ref": "gov-fake-1",
            "reason_code": "ALLOW"}


def _now():
    return datetime(2026, 10, 9, 12, 0, 0, tzinfo=timezone.utc)


def _plan(tmp_path, n=3, **kw):
    kw.setdefault("queue_records", _recs(n))
    kw.setdefault("quota_observation", {"nvidia_paused": True})
    kw.setdefault("govern_fn", _allow)
    kw.setdefault("cycle", 7)
    kw.setdefault("window_id", "w-t")
    kw.setdefault("now_fn", _now)
    kw.setdefault("plans_path", tmp_path / "plans.jsonl")
    kw.setdefault("shadow_log_dir", tmp_path / "shq")
    return shadow.build_shadow_plan(**kw)


def test_plan_builds_and_chains(tmp_path):
    p1 = _plan(tmp_path)
    assert p1["schema"] == shadow.PLAN_SCHEMA
    assert p1["mode"] == "shadow" and p1["cycle"] == 7
    assert len(p1["allocations"]) == 3
    assert p1["allocator_crashes"] == 0
    assert p1["quota_observation"] == {"nvidia_paused": True}
    a0 = p1["allocations"][0]
    assert a0["queue_task_id"] == "t-000"
    assert a0["provider"] == "nvidia"
    assert a0["governor_receipt_ref"] == "gov-fake-1"
    p2 = _plan(tmp_path, cycle=8)
    assert p2["prev_hash"] == p1["seal"]
    lines = (tmp_path / "plans.jsonl").read_text().strip().split("\n")
    assert len(lines) == 2


def test_plan_bounded(tmp_path):
    p = _plan(tmp_path, n=100)
    assert len(p["allocations"]) == shadow.MAX_PLAN_UNITS
    qo = p["queue_observed"]
    assert qo["queued_total"] == 100
    assert qo["planned_units"] == shadow.MAX_PLAN_UNITS
    assert qo["unique_task_ids"] == shadow.MAX_PLAN_UNITS


def test_plan_empty_queue(tmp_path):
    p = _plan(tmp_path, n=0)
    assert p["allocations"] == [] and p["allocator_crashes"] == 0
    assert p["queue_observed"]["queued_total"] == 0


def test_plan_crash_recorded(tmp_path):
    p = _plan(tmp_path, queue_records=["boom"])
    assert p["allocator_crashes"] == 1
    assert "AttributeError" in p["crash_detail"]
    assert p["allocations"] == []
    # crash is evidence, not silence: the plan still lands, chained
    assert (tmp_path / "plans.jsonl").is_file()


def test_plan_deny_refusals(tmp_path):
    def _deny(proposal):
        return {"allowed": False, "reason_code": "UNAVAILABLE",
                "governor_receipt_ref": ""}

    p = _plan(tmp_path, govern_fn=_deny)
    assert p["allocations"] == []
    assert len(p["refusals"]) == 3
    assert p["allocator_crashes"] == 0


def _actuals_for(plan, order, provider_over=None, extra=()):
    prov = provider_over or {}
    out = []
    amap = {a["queue_task_id"]: a for a in plan["allocations"]}
    for i, tid in enumerate(order):
        a = amap[tid]
        pr, mo = prov.get(tid, (a["provider"], a["model"]))
        out.append({"task_id": tid, "provider": pr, "model": mo,
                    "ts": f"2026-10-09T12:0{i}:00Z"})
    for tid in extra:
        out.append({"task_id": tid, "provider": "gemini",
                    "model": "gemini-direct",
                    "ts": "2026-10-09T12:09:00Z"})
    return out


def test_compare_all_match(tmp_path):
    plan = _plan(tmp_path)
    order = [a["queue_task_id"] for a in plan["allocations"]]
    rcpts = shadow.compare_shadow(
        plan=plan, actual_dispatches=_actuals_for(plan, order),
        receipts_path=tmp_path / "rcpt.jsonl", now_fn=_now)
    assert [r["payload"]["class"] for r in rcpts] == ["MATCH"] * 3
    assert shadow.verify_receipts(tmp_path / "rcpt.jsonl") == \
        {"receipts": 3, "verified": True}


def test_compare_divergences(tmp_path):
    plan = _plan(tmp_path, n=4)
    # t-000 MATCH; t-001+t-002 swapped -> ORDER_DIFF both;
    # t-003 other provider -> PROVIDER_DIFF; t-009 extra -> UNPLANNED
    actuals = _actuals_for(
        plan, ["t-000", "t-002", "t-001"],
        provider_over={"t-002": ("gemini", "gemini-direct")},
        extra=("t-009",))
    rcpts = shadow.compare_shadow(
        plan=plan, actual_dispatches=actuals,
        receipts_path=tmp_path / "rcpt.jsonl", now_fn=_now)
    got = {r["payload"]["task_id"]: r["payload"]["class"] for r in rcpts}
    assert got == {"t-000": "MATCH", "t-001": "ORDER_DIFF",
                   "t-002": "PROVIDER_DIFF", "t-003": "PLAN_UNEXECUTED",
                   "t-009": "UNPLANNED_DISPATCH"}
    # sealed + chained: independent verify_chain passes
    envs = [json.loads(l) for l in
            (tmp_path / "rcpt.jsonl").read_text().strip().split("\n")]
    _env.verify_chain(envs)
    assert shadow.verify_receipts(tmp_path / "rcpt.jsonl")["receipts"] == 5


def test_receipts_chain_across_cycles(tmp_path):
    p1 = _plan(tmp_path, cycle=1)
    p2 = _plan(tmp_path, cycle=2)
    rp = tmp_path / "rcpt.jsonl"
    shadow.compare_shadow(plan=p1, actual_dispatches=[],
                          receipts_path=rp, now_fn=_now)
    shadow.compare_shadow(plan=p2, actual_dispatches=[],
                          receipts_path=rp, now_fn=_now)
    envs = [json.loads(l) for l in rp.read_text().strip().split("\n")]
    assert len(envs) == 6  # 3 planned each, all PLAN_UNEXECUTED
    assert all(e["payload"]["class"] == "PLAN_UNEXECUTED" for e in envs)
    _env.verify_chain(envs)


def test_actuals_readers(tmp_path):
    fold = tmp_path / "d.jsonl"
    fold.write_text(
        '{"event":"dispatched","task_id":"t-001","source":"nvidia",'
        '"at":"2026-10-09T12:01:00Z"}\n'
        '{"event":"completed","task_id":"t-001","source":"nvidia",'
        '"at":"2026-10-09T12:02:00Z"}\n'
        "not json\n"
        '{"event":"dispatched","task_id":"t-002","source":"gemini",'
        '"at":"2026-10-09T11:59:00Z"}\n', encoding="utf-8")
    rows, skipped = shadow.actuals_from_dispatch_fold(
        since_ts="2026-10-09T12:00:00Z", dispatches_path=fold)
    assert skipped == 1
    assert [(r["task_id"], r["provider"]) for r in rows] == [("t-001",
                                                             "nvidia")]
    ex = tmp_path / "e.jsonl"
    ex.write_text('{"id":"ex-1","source":"nvidia","model":"m",'
                  '"ts":"2026-10-09T12:03:00Z"}\n', encoding="utf-8")
    rows, _ = shadow.actuals_from_executions(
        since_ts="2026-10-09T12:00:00Z", executions_path=ex)
    assert rows[0]["task_id"] == "ex-1"


def test_actuals_missing_file(tmp_path):
    rows, skipped = shadow.actuals_from_dispatch_fold(
        since_ts="2026-10-09T12:00:00Z",
        dispatches_path=tmp_path / "nope.jsonl")
    assert rows == [] and skipped == 0


def test_window_id_format():
    wid = shadow.window_id(_now)
    assert wid == "w-20261009T120000Z"


def test_latest_plan(tmp_path):
    assert shadow.latest_plan(
        plans_path=tmp_path / "p.jsonl") is None
    _plan(tmp_path, cycle=1, window_id="w-a")
    _plan(tmp_path, cycle=2, window_id="w-a")
    _plan(tmp_path, cycle=3, window_id="w-b")
    pp = tmp_path / "plans.jsonl"
    assert shadow.latest_plan(
        plans_path=pp, window_id="w-a")["cycle"] == 2
    assert shadow.latest_plan(
        plans_path=pp, window_id="w-a",
        before_cycle=2)["cycle"] == 1
    assert shadow.latest_plan(
        plans_path=pp, window_id="w-z") is None


def test_actuals_from_queue(tmp_path):
    plan = _plan(tmp_path, n=3)
    cur = [{"task_id": "t-000", "status": "completed"},
           {"task_id": "t-001", "status": "queued"},
           {"task_id": "t-002", "status": "failed"},
           {"task_id": "t-007", "status": "completed"}]
    actuals = shadow.actuals_from_queue(plan, cur)
    assert [(a["task_id"], a["status"]) for a in actuals] == [
        ("t-000", "completed"), ("t-002", "failed")]
    assert all(a["evidence"] == "queue-transition" for a in actuals)
    rcpts = shadow.compare_shadow(
        plan=plan, actual_dispatches=actuals,
        receipts_path=tmp_path / "r.jsonl", now_fn=_now)
    got = {r["payload"]["task_id"]: r["payload"]["class"]
           for r in rcpts}
    # provider/order unknown -> MATCH on dispatch, never a false DIFF
    assert got == {"t-000": "MATCH", "t-001": "PLAN_UNEXECUTED",
                   "t-002": "MATCH"}


def test_queued_ids_recorded(tmp_path):
    p = _plan(tmp_path, n=5)
    assert p["queued_ids"] == [f"t-{i:03d}" for i in range(5)]
    assert p["queued_ids_capped"] is False


def test_govern_sees_queue_record(tmp_path):
    seen = []

    def _gov(p):
        seen.append(p)
        return {"allowed": True, "governor_receipt_ref": "g1",
                "reason_code": "ALLOW"}

    _plan(tmp_path, n=2, govern_fn=_gov)
    assert [p["queue_record"]["task_id"] for p in seen] == ["t-000",
                                                           "t-001"]


def test_plan_unique_task_ids(tmp_path):
    recs = ([{"task_id": "t-dup"}] * 3
            + [{"task_id": "t-001"}])
    p = _plan(tmp_path, queue_records=recs)
    assert p["queue_observed"]["unique_task_ids"] == 2
    rcpts = shadow.compare_shadow(
        plan=p, actual_dispatches=[],
        receipts_path=tmp_path / "r.jsonl", now_fn=_now)
    assert len(rcpts) == 2  # comparator keys on task identity
