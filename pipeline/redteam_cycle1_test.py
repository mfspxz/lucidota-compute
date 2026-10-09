"""Red-team cycle 1 vs ~/workspace/compute/pipeline/.

New attacks (not repeating wave 5): parser encoding/unicode surface,
allocator numeric contract, retry closed-vocabulary edges, shadow receipt
taxonomy, measured-value JSON validity, partitioner adversarial inputs.
Fake providers / virtual time only. 0 real provider calls.

Conventions: tests prefixed t_ are BEHAVIOR LOCKS (verified deterministic
behavior, must keep holding). Tests prefixed rt1_ are attacks; a FAILING
rt1_ test before a fix = confirmed defect.
"""

import math
import time
from datetime import datetime, timezone
from pathlib import Path

import pytest

UTC = timezone.utc


def _now():
    return datetime(2026, 10, 9, tzinfo=UTC)


# ---------------------------------------------------------------------------
# C1-001: non-finite floats in CheckResult.measured emit invalid JSON [MEDIUM]
# ---------------------------------------------------------------------------

def test_rt1_001_inf_measured_rejected():
    from checks import CheckResult
    with pytest.raises(ValueError, match="non-finite float"):
        CheckResult(task_id="t", tier=3, op="calculate", passed=True,
                    evidence_refs=["e"], measured={"x": float("inf")})


def test_rt1_001_nan_measured_rejected():
    from checks import CheckResult
    with pytest.raises(ValueError, match="non-finite float"):
        CheckResult(task_id="t", tier=3, op="calculate", passed=True,
                    evidence_refs=["e"], measured={"x": float("nan")})


def test_rt1_001_neginf_measured_rejected():
    from checks import CheckResult
    with pytest.raises(ValueError, match="non-finite float"):
        CheckResult(task_id="t", tier=3, op="calculate", passed=True,
                    evidence_refs=["e"], measured={"x": float("-inf")})


def test_rt1_001_finite_float_still_ok():
    """Ordinary floats serialize as valid JSON; only non-finite rejected."""
    import json
    from checks import CheckResult
    cr = CheckResult(task_id="t", tier=3, op="calculate", passed=True,
                     evidence_refs=["e"], measured={"x": 1.5, "n": 3})
    json.loads(json.dumps(cr.to_dict()))  # round-trips


# ---------------------------------------------------------------------------
# C1-002: corrupt shadow receipt line must fail closed as verification [MED]
# ---------------------------------------------------------------------------

def test_rt1_002_corrupt_receipt_is_verification_error(tmp_path):
    import sys
    sys.path.insert(0, str(Path("..").resolve()))
    from pipeline import shadow
    p = tmp_path / "r.jsonl"
    p.write_text('{"env":"x"}\nNOT JSON{{{\n')
    with pytest.raises(shadow.ShadowError, match="corrupt shadow receipt"):
        shadow.verify_receipts(p)


def test_rt1_002_shadow_error_is_value_error():
    from pipeline.shadow import ShadowError
    assert issubclass(ShadowError, ValueError)


def test_rt1_002_missing_file_still_ok(tmp_path):
    from pipeline import shadow
    r = shadow.verify_receipts(tmp_path / "nope.jsonl")
    assert r == {"receipts": 0, "verified": True}


# ---------------------------------------------------------------------------
# Behavior locks: parser encoding / unicode surface (verified deterministic)
# ---------------------------------------------------------------------------

def test_t_unicode_digits_deterministic():
    from workorder import parse_workorder
    pw, errs = parse_workorder(
        "Objective: x\n\nDevelopment rules:\n- r\n\nGoal \u0661\u0662: T\nb\n")
    assert pw is None
    assert any("numbering must start at 1 (found 12)" in e for e in errs)


def test_t_bom_is_missing_objective():
    from workorder import parse_workorder
    pw, errs = parse_workorder(
        "\ufeffObjective: x\n\nDevelopment rules:\n- r\n\nGoal 1: T\nb\n")
    assert pw is None
    assert any("missing 'Objective:'" in e for e in errs)


def test_t_note_body_line_is_trailer_error():
    from workorder import parse_workorder
    pw, errs = parse_workorder(
        "Objective: x\n\nDevelopment rules:\n- r\n\nGoal 1: T\nNote: body\n")
    assert pw is None
    assert any("unknown trailer key 'Note'" in e for e in errs)


def test_t_dup_depends_preserved():
    from workorder import parse_workorder
    pw, errs = parse_workorder(
        "Objective: x\n\nDevelopment rules:\n- r\n\n"
        "Goal 1: T\nDepends-On: 2, 2\n\nGoal 2: U\nb\n")
    assert pw is not None, errs
    assert pw.goals[0].depends_on == [2, 2]


def test_t_out_of_order_goals_sorted():
    from workorder import parse_workorder
    pw, errs = parse_workorder(
        "Objective: x\n\nDevelopment rules:\n- r\n\nGoal 2: U\nb\n\nGoal 1: T\nb\n")
    assert pw is not None, errs
    assert [g.n for g in pw.goals] == [1, 2]


def test_t_crlf_parses():
    from workorder import parse_workorder
    pw, errs = parse_workorder(
        "Objective: x\r\n\r\nDevelopment rules:\r\n- r\r\n\r\nGoal 1: T\r\nb\r\n")
    assert pw is not None, errs


def test_t_10mb_line_no_redos():
    from workorder import parse_workorder
    big = "Objective: x\n\nDevelopment rules:\n- r\n\nGoal 1: T\n" + "z" * 10_000_000 + "\n"
    t0 = time.time()
    pw, errs = parse_workorder(big)
    assert time.time() - t0 < 10
    assert pw is None
    assert any("body exceeds 4096 chars" in e for e in errs)


# ---------------------------------------------------------------------------
# Behavior locks: allocator numeric contract (verified)
# ---------------------------------------------------------------------------

def _coord():
    from pipeline.allocate import QuotaCoordinator
    c = QuotaCoordinator(now_fn=_now)
    c.pools["p"] = {"limit": 100, "held": 0}
    return c


@pytest.mark.parametrize("units", [0, -1, 1.5, True, "3"])
def test_t_bad_units_hard_constraint(units):
    c = _coord()
    r = c.reserve("p", {"task_id": "t", "units": units, "minter": "allocator"})
    assert r.get("reason_code") == "HARD_CONSTRAINT"


def test_t_units_i64max_over_refused():
    c = _coord()
    r = c.reserve("p", {"task_id": "t", "units": 2 ** 63, "minter": "allocator"})
    assert r.get("reason_code") == "HARD_CONSTRAINT"


def test_t_units_i64max_valid_but_over_budget():
    c = _coord()
    r = c.reserve("p", {"task_id": "t", "units": 2 ** 63 - 1, "minter": "allocator"})
    assert r.get("reason_code") == "BUDGET_EXCEEDED"


def test_t_200_deep_chain_terminates():
    from pipeline.allocate import schedule_order
    allocs = [{"task_id": f"t{i}", "tier": 3, "unit_ref": f"u{i}",
               "t3_result_refs": [],
               "depends_on_task_ids": [f"t{i - 1}"] if i else []}
              for i in range(200)]
    t0 = time.time()
    order = schedule_order(allocs, terminal_results={})
    assert time.time() - t0 < 5
    assert len(order) == 200


# ---------------------------------------------------------------------------
# Behavior locks: retry closed vocabulary (verified)
# ---------------------------------------------------------------------------

def test_t_retry_bogus_class_raises():
    from pipeline.retry import next_action
    with pytest.raises(ValueError):
        next_action("BOGUS", 1, 3)


def test_t_retry_bad_tier_raises():
    from pipeline.retry import next_action
    with pytest.raises(ValueError):
        next_action("RETRYABLE", 1, 0)


def test_t_retry_attempt_zero_raises():
    from pipeline.retry import next_action
    with pytest.raises(ValueError):
        next_action("RETRYABLE", 0, 3)


def test_t_retry_huge_attempt_bounded():
    from pipeline.retry import next_action
    assert next_action("RETRYABLE", 10 ** 9, 3) == "dead_letter"


# ---------------------------------------------------------------------------
# Behavior locks: worker / prompts contracts (verified)
# ---------------------------------------------------------------------------

def test_t_t3_envelope_none_prompt_rejected():
    from pipeline.worker import t3_envelope, WorkerError
    unit = {"unit_id": "u", "goal_n": 1, "goal_ref": "1",
            "prompt_ref": {"prompt_id": "p", "version": "1", "sha256": "s"}}
    with pytest.raises(WorkerError):
        t3_envelope(unit, None)


def test_t_prompt_duplicate_rejected(tmp_path):
    import hashlib
    from pipeline.prompts import PromptRegistry
    reg = PromptRegistry()
    text = "hello"
    sha = hashlib.sha256(text.encode()).hexdigest()
    reg.register("p1", "1", text, sha)
    with pytest.raises(ValueError):
        reg.register("p1", "1", text + "!", hashlib.sha256(
            (text + "!").encode()).hexdigest())


# ---------------------------------------------------------------------------
# Behavior locks: partitioner adversarial inputs (verified)
# ---------------------------------------------------------------------------

def test_t_subdivide_giant_paragraph_terminates():
    from pipeline.partition import maybe_subdivide
    from pipeline.goaltypes import GoalType
    goal = {"n": 1, "type": "longform", "title": "T",
            "body": "x" * 200000, "depends_on": []}
    gt = GoalType("longform", True, "splittable")
    t0 = time.time()
    out = maybe_subdivide(goal, gt, {"max_input_bytes": 1000})
    assert time.time() - t0 < 5
    assert len(out) >= 1
    # deterministic: same input -> same output
    out2 = maybe_subdivide(goal, gt, {"max_input_bytes": 1000})
    assert [u.get("sub_sha256") for u in out] == [u.get("sub_sha256") for u in out2]


def test_t_group_3000_goals_terminates():
    from pipeline.partition import group_related
    pw = {"goals": [{"n": i, "type": "generic", "title": "T", "body": "b",
                     "depends_on": [], "group": "g"} for i in range(1, 3001)]}
    t0 = time.time()
    bundles = group_related(pw, [])
    assert time.time() - t0 < 5
    assert len(bundles) == 1


def test_t_standalone_unknown_ctx_ref_false():
    from pipeline.partition import can_standalone
    goal = {"n": 1, "depends_on": [], "group": None,
            "context_refs": ["goal:999"]}
    pw = {"goals": [{"n": 1}]}
    assert can_standalone(goal, pw) is False
