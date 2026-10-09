"""Red-team cycle 2 vs ~/workspace/compute/pipeline/.

New attacks (not repeating cycle 1 or wave 5): adapter contract edges,
circular bundle dependencies, idempotency re-delivery, allocator
refusal/tidy paths, shadow crash-evidence, t2/t3 gate edges, sweep_expiry
with virtual time. Fake providers / virtual time only. 0 real calls.

t_ = behavior lock (verified deterministic). rt2_ = attack; a failing
rt2_ before a fix = confirmed defect.
"""

import shutil
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

UTC = timezone.utc


def _now():
    return datetime(2026, 10, 9, tzinfo=UTC)


def _t3_unit():
    from pipeline.worker import t3_envelope
    unit = {"unit_id": "u1", "task_id": "t9", "goal_n": 1, "goal_ref": "1",
            "tier": 3, "work_order_id": "wo1",
            "prompt_ref": {"prompt_id": "p", "version": "1", "sha256": "s"}}
    return t3_envelope(unit, "do the thing")


def _adapter(ret):
    class A:
        schema = "t"
        version = "1"

        def execute(self, envelope):
            return ret

    return A()


# ---------------------------------------------------------------------------
# C2-001: AttemptRecord accepted any terminal_state string [MEDIUM]
# ---------------------------------------------------------------------------

def test_rt2_001_garbage_state_rejected():
    from pipeline.worker import AttemptRecord
    with pytest.raises(ValueError, match="closed vocabulary"):
        AttemptRecord(task_id="t", tier=3, attempt=1, allocation_ref="a",
                      artifact_ref="b", check_result_ref=None,
                      terminal_state="GARBAGE")


@pytest.mark.parametrize("state", ["running", "completed", "failed",
                                   "timeout", "dead_letter", "blocked"])
def test_rt2_001_valid_states_accepted(state):
    from pipeline.worker import AttemptRecord
    r = AttemptRecord(task_id="t", tier=3, attempt=1, allocation_ref="a",
                      artifact_ref="b", check_result_ref=None,
                      terminal_state=state)
    assert r.terminal_state == state


# ---------------------------------------------------------------------------
# Adapter contract: malformed results fail, never guess, never crash
# ---------------------------------------------------------------------------

def test_t_adapter_good_nested_dirs(tmp_path):
    from pipeline.worker import run_unit
    d = tmp_path / "a" / "b" / "c"
    rec = run_unit(_t3_unit(), {"task_id": "t9", "reservation_id": "r9"},
                   _adapter({"artifact_text": "hello", "response": None,
                             "elapsed_seconds": 0.1}),
                   artifact_dir=str(d))
    assert rec.terminal_state == "completed"
    assert d.is_dir() and Path(rec.artifact_ref).exists()


@pytest.mark.parametrize("ret, frag", [
    ({"response": None}, "adapter_malformed"),
    (b"bytes", "adapter_malformed"),
    (None, "adapter_malformed"),
    ({"artifact_text": 123}, "adapter_malformed"),
    ({"artifact_text": "x", "elapsed_seconds": -5}, "adapter_malformed"),
    ({"artifact_text": "x", "elapsed_seconds": "soon"}, "adapter_malformed"),
])
def test_t_adapter_malformed_fails_closed(tmp_path, ret, frag):
    from pipeline.worker import run_unit
    rec = run_unit(_t3_unit(), {"task_id": "t9", "reservation_id": "r9"},
                   _adapter(ret), artifact_dir=str(tmp_path))
    assert rec.terminal_state == "failed"
    assert frag in rec.receipt.get("failure_reason", "")


def test_t_adapter_raise_becomes_failed(tmp_path):
    from pipeline.worker import run_unit

    class Boom:
        schema = "t"
        version = "1"

        def execute(self, envelope):
            raise RuntimeError("boom")

    rec = run_unit(_t3_unit(), {"task_id": "t9", "reservation_id": "r9"},
                   Boom(), artifact_dir=str(tmp_path))
    assert rec.terminal_state == "failed"
    assert "adapter_exception" in rec.receipt.get("failure_reason", "")


# ---------------------------------------------------------------------------
# Allocator: circular deps, refusals, idempotent re-delivery, expiry
# ---------------------------------------------------------------------------

def test_t_circular_bundle_deps_both_blocked_no_hang():
    from pipeline.allocate import schedule_order

    def b2(tid, bid, refs, deps):
        return {"task_id": tid, "tier": 2, "unit_ref": bid,
                "assignment": {"bundle_id": bid, "t3_result_refs": refs,
                               "depends_on_bundles": deps}}

    order = schedule_order([b2("a", "A", ["rA"], ["B"]),
                            b2("b", "B", ["rB"], ["A"])],
                           terminal_results={})
    assert order == []


def test_t_self_dep_bundle_terminal_ref_schedulable():
    from pipeline.allocate import schedule_order
    alloc = {"task_id": "s", "tier": 2, "unit_ref": "S",
             "assignment": {"bundle_id": "S", "t3_result_refs": ["rS"],
                            "depends_on_bundles": ["S"]}}
    order = schedule_order([alloc],
                           terminal_results={"rS": {"state": "completed"}})
    assert [a["task_id"] for a in order] == ["s"]


def test_t_unknown_pool_refused_unavailable():
    from pipeline.allocate import QuotaCoordinator
    c = QuotaCoordinator(now_fn=_now)
    r = c.reserve("nope", {"task_id": "t", "units": 1, "minter": "allocator"})
    assert r.get("reason_code") == "UNAVAILABLE"


def test_t_reconcile_unknown_id_silent_noop():
    from pipeline.allocate import QuotaCoordinator
    c = QuotaCoordinator(now_fn=_now)
    c.pools["p"] = {"limit": 1, "held": 0}
    assert c.reconcile("no-such-id", 1) is None  # idempotent, no raise


def test_t_idempotency_key_no_double_spend():
    from pipeline.allocate import QuotaCoordinator
    c = QuotaCoordinator(now_fn=_now)
    c.pools["p"] = {"limit": 1, "held": 0}
    req = {"task_id": "t", "units": 1, "minter": "a", "idempotency_key": "k1"}
    r1 = c.reserve("p", req)
    r2 = c.reserve("p", req)
    assert r1["reservation_id"] == r2["reservation_id"]
    assert c.pools["p"]["held"] == 1  # quota spent once


def test_t_sweep_expired_frees_capacity():
    from pipeline.allocate import QuotaCoordinator
    now = [_now()]
    c = QuotaCoordinator(now_fn=lambda: now[0])
    c.pools["p"] = {"limit": 1, "held": 0}
    c.reserve("p", {"task_id": "t", "units": 1, "minter": "a"})
    assert c.pools["p"]["held"] == 1
    now[0] += timedelta(days=2)  # past default TTL
    expired = c.sweep_expired()
    assert len(expired) == 1 and c.pools["p"]["held"] == 0


def test_t_non_rpm_kind_refused():
    from pipeline.allocate import QuotaCoordinator
    c = QuotaCoordinator(now_fn=_now)
    c.pools["p"] = {"limit": 100, "held": 0}
    r = c.reserve("p", {"task_id": "t", "units": 1, "minter": "a"}, kind="tpm")
    assert r.get("reason_code") == "NO_MEASURED_EVIDENCE"


# ---------------------------------------------------------------------------
# Gates: t2/t3 edge behavior
# ---------------------------------------------------------------------------

def test_t_t3_check_wrong_tier_raises():
    from pipeline.checks import check_t3_completion
    with pytest.raises(ValueError, match="unit.tier must be 3"):
        check_t3_completion({"task_id": "t", "tier": 2}, {"artifact_text": "x"})


def test_t_t2_check_empty_artifacts_fails():
    # Cycle-5 lane 5C (C5C-001) hardened this: a zero-member bundle used to
    # raise an accidental ValueError from the CheckResult constructor; it
    # now returns a deliberate fail-closed verdict. Intent unchanged: it
    # fails, never passes.
    from pipeline.checks import check_t2_consistency
    r = check_t2_consistency({"task_id": "t", "tier": 2}, [])
    assert r.passed is False


# ---------------------------------------------------------------------------
# Partition: unknown goal type (parser can't emit one; lock the fallback)
# ---------------------------------------------------------------------------

def test_t_unknown_goal_type_partitions_normally():
    from pipeline.partition import partition_checklist
    pw = {"goals": [{"n": 1, "type": "nope", "title": "T", "body": "b",
                     "depends_on": []}]}
    units = partition_checklist(pw)
    assert len(units) == 1 and units[0]["tier"] == 3


# ---------------------------------------------------------------------------
# Shadow: crash evidence, missing plan
# ---------------------------------------------------------------------------

def test_t_shadow_plan_govern_crash_recorded():
    from pipeline import shadow

    def bad_gov(proposal):
        raise RuntimeError("gov down")

    plan = shadow.build_shadow_plan(
        queue_records=[{"task_id": "t1", "status": "queued"}],
        quota_observation={}, govern_fn=bad_gov, cycle="c1")
    # The allocator catches govern_fn per proposal: refusal recorded with
    # the exception detail, no allocation made, never silent.
    assert plan["allocations"] == []
    assert len(plan["refusals"]) == 1
    assert "RuntimeError: gov down" in plan["refusals"][0]["detail"]


def test_t_shadow_latest_plan_missing_none(tmp_path):
    from pipeline import shadow
    assert shadow.latest_plan(plans_path=tmp_path / "nope.jsonl") is None


def test_t_shadow_verify_chain_bad_signature(tmp_path):
    from pipeline import shadow
    import sys
    sys.path.insert(0, str(Path("..").resolve()))
    # A receipts file with a syntactically valid but unverifiable envelope
    # must fail closed at verify_chain, not pass silently.
    p = tmp_path / "r.jsonl"
    p.write_text('{"schema": "x", "payload": {}}\n')
    with pytest.raises(Exception):
        shadow.verify_receipts(p)
