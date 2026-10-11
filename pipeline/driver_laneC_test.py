"""Driver guards tests (Goals 4-5): tier checks, retry loop, quota guards.

No provider calls. Dead-letter + quota-log writes go to tmp_path only.
"""

from __future__ import annotations

import json

import pytest

import allocate
import checks
import driver_guards as dg
import retry
import worker
from driver_guards import (
    QuotaGuard,
    RetryLoop,
    apply_terminal_state,
    band_pause_report,
    check_ref_terminal,
    classify_check,
    dead_letter_receipt,
    new_attempt_record,
    next_driver_action,
    run_tier_check,
    t1_check_ready,
    t2_check_ready,
)


def _t3_unit():
    return {
        "task_id": "task-t3a",
        "item_id": "item-1",
        "tier": 3,
        "completion_condition": {"required_fields": ["out"]},
    }


def _t3_artifact():
    return {
        "task_id": "task-t3a",
        "item_id": "item-1",
        "out": "done",
        "content": "artifact bytes",
    }


def _t2_bundle():
    return {
        "task_id": "task-t2a",
        "item_ids": ["i1", "i2"],
        "comparisons": [],
        "t3_result_refs": ["cr-i1", "cr-i2"],
    }


def _t2_artifacts():
    return [
        {"item_id": "i1", "content": "alpha"},
        {"item_id": "i2", "content": "beta"},
    ]


def _t1_kit():
    return {
        "task_id": "task-t1a",
        "tier2_refs": [{"check_id": "c1", "outcome": "pass"},
                       {"check_id": "c2", "outcome": "pass"}],
        "evidence_per_item": {"g1": ["e1"]},
        "checklist": ["g1"],
        "acceptance": {},
        "context_scope": {"evidence_refs": ["e1"]},
    }


def _coord(tmp_path):
    return allocate.QuotaCoordinator(log_path=str(tmp_path / "q.jsonl"))


def _nvidia_pool(guard):
    return guard.pool_for(3)


# ---------------------------------------------------------------------------
# run_tier_check dispatch
# ---------------------------------------------------------------------------

def test_t3_check_dispatch_pass():
    """MIXED: pass routing is a property; op string is a pin"""
    r = run_tier_check(3, _t3_unit(), _t3_artifact())
    assert isinstance(r, checks.CheckResult)
    assert r.passed is True and r.op == "t3-completion"


def test_t3_check_dispatch_fail():
    """PROPERTY: fail routing"""
    bad = dict(_t3_artifact())
    del bad["out"]
    r = run_tier_check(3, _t3_unit(), bad)
    assert r.passed is False


def test_t2_check_dispatch_pass():
    """MIXED: pass routing is a property; op string is a pin"""
    r = run_tier_check(2, _t2_bundle(), _t2_artifacts())
    assert r.passed is True and r.op == "t2-consistency"


def test_t1_check_dispatch_pass():
    """MIXED: pass routing is a property; op string is a pin"""
    r = run_tier_check(1, _t1_kit(), {"content": "done"})
    assert r.passed is True and r.op == "t1-coherence"


def test_bad_tier_rejected():
    """PROPERTY: bad tier rejected"""
    with pytest.raises(ValueError):
        run_tier_check(4, {}, {})


# ---------------------------------------------------------------------------
# tier gates
# ---------------------------------------------------------------------------

def test_check_ref_terminal_both_outcomes():
    """PROPERTY: pass and fail are terminal; absent is not"""
    assert check_ref_terminal("cr-1", {"cr-1": "pass"})
    assert check_ref_terminal("cr-2", {"cr-2": "fail"})
    assert not check_ref_terminal("cr-9", {})


def test_t2_gated_until_members_terminal():
    """PROPERTY: T2 gated until members terminal"""
    assert not t2_check_ready(_t2_bundle(), {})
    assert not t2_check_ready(_t2_bundle(), {"cr-i1": "pass"})
    assert t2_check_ready(_t2_bundle(), {"cr-i1": "pass", "cr-i2": "fail"})


def test_t2_empty_refs_not_ready():
    """PROPERTY: empty refs never ready"""
    b = dict(_t2_bundle())
    b["t3_result_refs"] = []
    assert not t2_check_ready(b, {})


def test_t1_gated_until_t2_terminal():
    """PROPERTY: T1 gated until T2 terminal"""
    assert not t1_check_ready(_t1_kit(), {})
    assert not t1_check_ready(_t1_kit(), {"c1": "pass"})
    assert t1_check_ready(_t1_kit(), {"c1": "pass", "c2": "pass"})


def test_t1_degenerate_kit_ready_with_evid():
    """PROPERTY: degenerate kit with evidence ready"""
    kit = {"task_id": "k", "context_scope": {"evidence_refs": ["e1"]}}
    assert t1_check_ready(kit, {})


def test_t1_no_evidence_not_ready():
    """PROPERTY: no evidence never ready"""
    kit = {"task_id": "k", "context_scope": {"evidence_refs": []}}
    assert not t1_check_ready(kit, {})


# ---------------------------------------------------------------------------
# failure classification
# ---------------------------------------------------------------------------

def test_classify_check_vocabulary():
    """PROPERTY: check-to-classification decision table"""
    ok = run_tier_check(3, _t3_unit(), _t3_artifact())
    bad = dict(_t3_artifact())
    del bad["out"]
    fail = run_tier_check(3, _t3_unit(), bad)
    unknown = run_tier_check(3, _t3_unit(), {"task_id": "task-t3a",
                                            "item_id": "item-1", "out": "x"})
    assert classify_check(ok) is None
    assert classify_check(fail) == "VERIFICATION_FAILURE"
    assert classify_check(unknown) == "RETRYABLE"


# ---------------------------------------------------------------------------
# fixed retry loop
# ---------------------------------------------------------------------------

def test_next_action_retryable_tail():
    """PROPERTY: retry decision table"""
    assert next_driver_action("VERIFICATION_FAILURE", 1, 3, 5) == "retry_at_tail"


def test_next_action_max_attempts_cap():
    """PROPERTY: max attempts caps retries"""
    assert next_driver_action("RETRYABLE", 3, 3, 3) == "dead_letter"


def test_next_action_class_exhausted():
    """PROPERTY: exhausted class dead-letters or fails"""
    assert next_driver_action("RETRYABLE", 5, 3, 5) == "dead_letter"
    assert next_driver_action("PERMANENT", 1, 3, 5) == "failed"
    assert next_driver_action("POLICY", 1, 3, 5) == "blocked"


def test_next_action_tier1_blocked():
    """PROPERTY: tier-1 failure blocks"""
    assert next_driver_action("RETRYABLE", 1, 1, 5) == "blocked"


def test_next_action_bad_max_attempts():
    """PROPERTY: contract on max_attempts"""
    with pytest.raises(ValueError):
        next_driver_action("RETRYABLE", 1, 3, 0)


def test_retry_loop_requeue_payload():
    """MIXED: requeue incrementing attempt is a property; 30s backoff is a policy pin"""
    loop = RetryLoop(max_attempts=5)
    out = loop.handle_failure("t-1", 3, "RETRYABLE", 1)
    assert out["action"] == "retry_at_tail"
    assert out["requeue"]["attempt"] == 2
    assert out["backoff_s"] == 30


def test_retry_exhaustion_dead_letter(tmp_path):
    """MIXED: exhaustion dead-lettering with sealed receipt is a property; exact JSONL fields are pins"""
    dl = tmp_path / "dead-letter.jsonl"
    loop = RetryLoop(max_attempts=3, dead_letter_path=dl)
    out = loop.handle_failure("t-fail", 3, "VERIFICATION_FAILURE", 3,
                              reason="check failed")
    assert out["action"] == "dead_letter"
    lines = dl.read_text().splitlines()
    assert len(lines) == 1
    record = json.loads(lines[0])
    assert record["task_id"] == "t-fail"
    assert record["terminal"] == "dead_letter"
    assert record["attempts"] == 3
    receipt = out["receipt"]
    assert receipt["terminal_state"] == "dead_letter"
    assert receipt["task_id"] == "t-fail"
    assert len(receipt["dead_letter_sha256"]) == 64


def test_retry_full_exhaustion_walk(tmp_path):
    """MIXED: action sequence is a decision-table property; exact wiring is a pin

Failing unit attempts 1..3 then lands dead-lettered with receipt."""
    dl = tmp_path / "dead-letter.jsonl"
    loop = RetryLoop(max_attempts=3, dead_letter_path=dl)
    outcomes = [loop.handle_failure("t-walk", 3, "VERIFICATION_FAILURE", a)
                for a in (1, 2, 3)]
    assert [o["action"] for o in outcomes] == ["retry_at_tail", "retry_at_tail",
                                              "dead_letter"]
    letters = retry.read_dead_letters(dl)
    assert len(letters) == 1
    assert letters[0]["terminal"] == "dead_letter"
    assert "receipt" in outcomes[2]


def test_blocked_stops_dependents():
    """PROPERTY: blocked propagates to dependents"""
    loop = RetryLoop()
    out = loop.handle_failure("t-1", 1, "POLICY", 1,
                              dependents=["t-2", "t-3"])
    assert out["action"] == "blocked"
    assert out["blocked_dependents"] == ["t-2", "t-3"]


def test_failed_terminal():
    """PROPERTY: permanent failure is terminal"""
    loop = RetryLoop()
    out = loop.handle_failure("t-1", 3, "PERMANENT", 1)
    assert out["action"] == "failed"


def test_handle_check_ok_and_fail(tmp_path):
    """PROPERTY: retry-policy decision table"""
    loop = RetryLoop(max_attempts=2, dead_letter_path=tmp_path / "dl.jsonl")
    ok = run_tier_check(3, _t3_unit(), _t3_artifact())
    assert loop.handle_check("t-1", 3, 1, ok)["action"] == "ok"
    bad = dict(_t3_artifact())
    del bad["out"]
    fail = run_tier_check(3, _t3_unit(), bad)
    out = loop.handle_check("t-1", 3, 2, fail)
    assert out["action"] == "dead_letter"


def test_dead_letter_receipt_sealed(tmp_path):
    """CHANGE-DETECTION: pins seal computation"""
    rec = retry.write_dead_letter("t-r", 3, "RETRYABLE", 5, "x",
                                  path=str(tmp_path / "seal.jsonl"),
                                  ts="2026-10-09T00:00:00Z")
    receipt = dead_letter_receipt(rec)
    import hashlib as _h
    expect = _h.sha256(json.dumps(
        rec, sort_keys=True, separators=(",", ":"),
        ensure_ascii=True).encode()).hexdigest()
    assert receipt["dead_letter_sha256"] == expect


def test_attempt_record_terminal_states():
    """PROPERTY: terminal-state mapping contract; bogus rejected"""
    rec = new_attempt_record("t-1", 3, 1, "alloc-1", "art-1")
    assert isinstance(rec, worker.AttemptRecord)
    assert rec.check_result_ref is None
    apply_terminal_state(rec, "dead_letter")
    assert rec.terminal_state == "dead_letter"
    apply_terminal_state(rec, "ok")
    assert rec.terminal_state == "completed"
    with pytest.raises(ValueError):
        apply_terminal_state(rec, "bogus")


# ---------------------------------------------------------------------------
# quota guards
# ---------------------------------------------------------------------------

def test_reserve_dispatch_with_idem(tmp_path):
    """CHANGE-DETECTION: pins guard reservation behavior"""
    guard = QuotaGuard(coordinator=_coord(tmp_path))
    out = guard.reserve_for_dispatch("t-1", 3, "att-1")
    assert "reservation" in out
    rsv = out["reservation"]
    assert rsv["state"] == "reserved"
    assert rsv["task_id"] == "t-1"


def test_idem_dedup_no_double_spend(tmp_path):
    """PROPERTY: idempotent reserve never double-spends"""
    guard = QuotaGuard(coordinator=_coord(tmp_path))
    pool = _nvidia_pool(guard)
    held0 = guard.coordinator.pools[pool]["held"]
    a = guard.reserve_for_dispatch("t-dup", 3, "att-1")
    b = guard.reserve_for_dispatch("t-dup", 3, "att-1")
    assert a["reservation"]["reservation_id"] == b["reservation"]["reservation_id"]
    assert guard.coordinator.pools[pool]["held"] == held0 + 1


def test_40th_concurrent_nvidia_refused(tmp_path):
    """PROPERTY: pool limit enforced; 39 is a policy pin

39 concurrent NVIDIA reservations hold; the 40th is refused."""
    guard = QuotaGuard(coordinator=_coord(tmp_path))
    pool = _nvidia_pool(guard)
    assert guard.coordinator.pools[pool]["limit"] == 39
    refused = None
    for i in range(40):
        out = guard.coordinator.reserve(
            pool, {"task_id": f"t-{i}", "attempt_id": "a",
                   "units": 1, "minter": "pipeline-driver",
                   "idempotency_key": f"k-{i}"})
        if out.get("refused"):
            refused = out
    assert refused is not None
    assert refused["reason_code"] == "BUDGET_EXCEEDED"
    assert guard.coordinator.pools[pool]["held"] == 39


def test_band_pause_at_055(tmp_path):
    """MIXED: pause behavior is a property; the 0.55 threshold is a policy pin

Below 0.55 util no pause; at >=0.55 NVIDIA dispatch pauses."""
    guard = QuotaGuard(coordinator=_coord(tmp_path))
    pool = _nvidia_pool(guard)
    coord = guard.coordinator
    for i in range(21):
        coord.reserve(pool, {"task_id": f"b-{i}", "attempt_id": "a",
                             "units": 1, "minter": "t",
                             "idempotency_key": f"bk-{i}"})
    assert dg.band_pause_report(guard.coordinator, pool) is None  # 21/39 = 0.538
    coord.reserve(pool, {"task_id": "b-21", "attempt_id": "a",
                         "units": 1, "minter": "t",
                         "idempotency_key": "bk-21"})
    pause = dg.band_pause_report(guard.coordinator, pool)  # 22/39 = 0.564
    assert pause is not None
    assert pause["paused"] is True
    assert pause["message"] == dg.BAND_PAUSE_MSG
    assert pause["threshold"] == 0.55


def test_band_pause_blocks_dispatch(tmp_path):
    """PROPERTY: paused pool blocks dispatch"""
    guard = QuotaGuard(coordinator=_coord(tmp_path))
    pool = _nvidia_pool(guard)
    coord = guard.coordinator
    for i in range(22):
        coord.reserve(pool, {"task_id": f"c-{i}", "attempt_id": "a",
                             "units": 1, "minter": "t",
                             "idempotency_key": f"ck-{i}"})
    out = guard.reserve_for_dispatch("t-new", 3, "att-1")
    assert "paused" in out
    assert out["paused"]["message"] == dg.BAND_PAUSE_MSG


def test_gemini_pool_not_band_guarded(tmp_path):
    """PROPERTY: band guard is nvidia-only"""
    guard = QuotaGuard(coordinator=_coord(tmp_path))
    gem = guard.pool_for(1)
    for i in range(6):
        guard.coordinator.reserve(gem, {"task_id": f"g-{i}", "attempt_id": "a",
                                        "units": 1, "minter": "t",
                                        "idempotency_key": f"gk-{i}"})
    assert dg.band_pause_report(guard.coordinator, gem) is None  # 6/10 = 0.6, not nvidia


def test_unmeasured_dim_refused(tmp_path):
    """PROPERTY: unmeasured dimensions refused"""
    guard = QuotaGuard(coordinator=_coord(tmp_path))
    pool = _nvidia_pool(guard)
    out = guard.refuse_unmeasured(pool, {"task_id": "t-1"}, "tpm")
    assert out.get("refused") is True
    assert out["reason_code"] == "NO_MEASURED_EVIDENCE"
    out2 = guard.reserve_for_dispatch("t-2", 3, "att-1", kind="concurrency")
    assert out2["refusal"]["reason_code"] == "NO_MEASURED_EVIDENCE"


def test_release_and_reconcile(tmp_path):
    """CHANGE-DETECTION: pins accounting transitions"""
    guard = QuotaGuard(coordinator=_coord(tmp_path))
    out = guard.reserve_for_dispatch("t-1", 3, "att-1")
    rid = out["reservation"]["reservation_id"]
    assert guard.release(rid) is True
    assert guard.release(rid) is False  # terminal: no double release
    out2 = guard.reserve_for_dispatch("t-2", 3, "att-2")
    rid2 = out2["reservation"]["reservation_id"]
    rec = guard.reconcile(rid2, 1)
    assert rec["state"] == "consumed"
    assert rec["actual_units"] == 1


def test_pool_for_bad_tier(tmp_path):
    """PROPERTY: bad tier raises"""
    guard = QuotaGuard(coordinator=_coord(tmp_path))
    with pytest.raises(allocate.AllocatorError):
        guard.pool_for(9)


def test_t1_degenerate_kit_ready_on_t3_terminal():
    # HIGH 2026-10-10 mirror of allocate.schedule_order: a degenerate kit
    # (no T2 tier) is ready once every T3 unit ref is terminal —
    # dead_letter counts, so partial composition proceeds.
    """PROPERTY: degenerate kit ready once T3 terminal; dead_letter counts"""
    kit = {"task_id": "k", "context_scope": {"tier2_result_refs": []}}
    allocs = [{"tier": 3, "task_id": "t-a", "unit_ref": "u-a"},
              {"tier": 3, "task_id": "t-b", "unit_ref": "u-b"}]
    assert not t1_check_ready(kit, {}, allocs)
    assert not t1_check_ready(kit, {"u-a": {}}, allocs)
    assert t1_check_ready(
        kit, {"u-a": {}, "u-b": {"terminal": "dead_letter"}}, allocs)
