"""PIPE-007 acceptance tests — deterministic check ops. Zero provider calls."""

import hashlib

import pytest

from checks import (
    OPS,
    CheckResult,
    assert_i64,
    calculate,
    check_t1_coherence,
    check_t2_consistency,
    check_t3_completion,
    compare_against_policy,
    compare_calculate,
    content_hash,
    route_track_stop,
)


def sha(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


# ---------------------------------------------------------------- compare ---

def test_compare_calculate_pass():
    """MIXED: hash and field verification passing is a property; op name and measured keys are pins"""
    content = "synthetic artifact body"
    artifact = {"task_id": "t-1", "content": content,
                "measured": {"lines": 42}}
    acceptance = {"expected_sha256": sha(content),
                  "checks": [{"field": "lines", "cmp": "eq", "value": 42}]}
    r = compare_calculate(artifact, acceptance)
    assert r.passed is True and r.op == "compare"
    assert r.evidence_refs and r.measured["content_sha256"] == sha(content)


def test_compare_calculate_hash_mismatch_fails():
    """PROPERTY: mismatched hash never passes"""
    artifact = {"task_id": "t-1", "content": "body",
                "measured": {"lines": 42}}
    acceptance = {"expected_sha256": sha("something else")}
    r = compare_calculate(artifact, acceptance)
    assert r.passed is False


def test_compare_calculate_unmeasurable_is_unknown():
    """PROPERTY: never inferred-pass; trinary logic"""
    r = compare_calculate({"task_id": "t-1"}, {"expected_sha256": sha("x")})
    assert r.passed is None  # never inferred-pass


def test_compare_calculate_command_results():
    """PROPERTY: command results verified against expectation"""
    artifact = {"task_id": "t-1", "content": "c",
                "command_results": [
                    {"command": "pytest -q", "exit_code": 0,
                     "stdout_sha256": sha("ok")}]}
    acceptance = {"expected_results": [
        {"command": "pytest -q", "exit_code": 0, "stdout_sha256": sha("ok")}]}
    assert compare_calculate(artifact, acceptance).passed is True
    bad = {"expected_results": [
        {"command": "pytest -q", "exit_code": 1, "stdout_sha256": sha("ok")}]}
    assert compare_calculate(artifact, bad).passed is False


# ------------------------------------------------------------ t3 completion --

def _unit(**kw):
    d = {"task_id": "t3-1", "tier": 3, "item_id": "goal-2",
         "completion_condition": {"required_fields": ["content", "item_id"]}}
    d.update(kw)
    return d


def test_t3_completion_pass():
    """MIXED: binding-correct completion passing is a property; op string is a pin"""
    r = check_t3_completion(_unit(), {"task_id": "t3-1", "item_id": "goal-2",
                                      "content": "done"})
    assert r.passed is True and r.op == "t3-completion" and r.tier == 3


def test_t3_completion_wrong_binding_fails():
    """PROPERTY: wrong binding fails"""
    r = check_t3_completion(_unit(), {"task_id": "t3-1", "item_id": "goal-9",
                                      "content": "done"})
    assert r.passed is False


def test_t3_completion_missing_field_fails():
    """PROPERTY: missing required field fails"""
    unit = _unit(completion_condition={"required_fields": ["content", "sig"]})
    r = check_t3_completion(unit, {"task_id": "t3-1", "item_id": "goal-2",
                                   "content": "done"})
    assert r.passed is False


def test_t3_completion_unmeasurable_unknown():
    # Content absent entirely: binding + fields pass, content unmeasurable.
    """PROPERTY: unmeasurable is unknown, not fail"""
    unit = _unit(completion_condition={"required_fields": ["item_id"]})
    r = check_t3_completion(unit, {"task_id": "t3-1", "item_id": "goal-2"})
    assert r.passed is None


def test_t3_completion_missing_required_field_fails():
    # Measurable absence of a required field is fail, not unknown.
    """PROPERTY: measurable absence is fail, not unknown"""
    r = check_t3_completion(_unit(), {"task_id": "t3-1", "item_id": "goal-2"})
    assert r.passed is False


def test_t3_completion_rejects_wrong_tier():
    """PROPERTY: tier contract enforced"""
    with pytest.raises(ValueError):
        check_t3_completion(_unit(tier=2), {"task_id": "t3-1"})


# ------------------------------------------------------------ t2 consistency -

def _art(item_id, **measured):
    return {"task_id": "t2-1", "item_id": item_id,
            "content": f"body-{item_id}", "measured": measured}


def test_t2_consistency_contradiction_beyond_bound_fails():
    """MIXED: contradiction failing is a property; exact spread value and measured key are pins"""
    bundle = {"task_id": "t2-1", "item_ids": ["a", "b"],
              "comparisons": [{"key": "latency_ms", "kind": "within",
                               "bound": 50}]}
    arts = [_art("a", latency_ms=10), _art("b", latency_ms=1000)]
    r = check_t2_consistency(bundle, arts)
    assert r.passed is False and r.op == "t2-consistency"
    assert r.measured["comparison:latency_ms:spread"] == 990


def test_t2_consistency_within_bound_passes():
    """PROPERTY: within bound passes"""
    bundle = {"task_id": "t2-1", "item_ids": ["a", "b"],
              "comparisons": [{"key": "latency_ms", "kind": "within",
                               "bound": 50}]}
    arts = [_art("a", latency_ms=10), _art("b", latency_ms=40)]
    assert check_t2_consistency(bundle, arts).passed is True


def test_t2_consistency_agree_kind():
    """PROPERTY: agree kind verified both ways"""
    bundle = {"task_id": "t2-1", "item_ids": ["a", "b"],
              "comparisons": [{"key": "schema_v", "kind": "agree"}]}
    assert check_t2_consistency(bundle, [_art("a", schema_v=3),
                                         _art("b", schema_v=3)]).passed is True
    assert check_t2_consistency(bundle, [_art("a", schema_v=3),
                                         _art("b", schema_v=4)]).passed is False


def test_t2_consistency_missing_member_fails():
    """MIXED: missing member failing is a property; the missing_items key is a pin"""
    bundle = {"task_id": "t2-1", "item_ids": ["a", "b"], "comparisons": []}
    r = check_t2_consistency(bundle, [_art("a")])
    assert r.passed is False and r.measured["missing_items"] == ["b"]


def test_t2_consistency_unmeasurable_value_unknown():
    """PROPERTY: unmeasurable comparison is unknown"""
    bundle = {"task_id": "t2-1", "item_ids": ["a", "b"],
              "comparisons": [{"key": "latency_ms", "kind": "within",
                               "bound": 50}]}
    arts = [_art("a", latency_ms=10), _art("b")]  # b has no measurement
    assert check_t2_consistency(bundle, arts).passed is None


# -------------------------------------------------------------- t1 coherence -

def _kit(**kw):
    d = {"task_id": "t1-1",
         "checklist": ["goal-1", "goal-2"],
         "tier2_refs": [{"check_id": "chk-aaa", "outcome": "pass"},
                        {"check_id": "chk-bbb", "outcome": "pass"}],
         "evidence_per_item": {"goal-1": [sha("e1")], "goal-2": [sha("e2")]},
         "acceptance": {"checks": [{"field": "tests_green", "cmp": "eq",
                                    "value": True}]}}
    d.update(kw)
    return d


def test_t1_coherence_pass():
    """MIXED: coherence passing is a property; op and tier strings are pins"""
    integrated = {"task_id": "t1-1", "content": "final",
                  "measured": {"tests_green": True}}
    r = check_t1_coherence(_kit(), integrated)
    assert r.passed is True and r.op == "t1-coherence" and r.tier == 1


def test_t1_coherence_failed_t2_ref_fails():
    """MIXED: failed T2 ref failing is a property; the t2_nonpass_refs key is a pin"""
    kit = _kit(tier2_refs=[{"check_id": "chk-aaa", "outcome": "fail"}])
    integrated = {"task_id": "t1-1", "content": "final",
                  "measured": {"tests_green": True}}
    r = check_t1_coherence(kit, integrated)
    assert r.passed is False
    assert r.measured["t2_nonpass_refs"] == ["chk-aaa"]


def test_t1_coherence_missing_evidence_fails():
    """MIXED: missing evidence failing is a property; the uncovered_items key is a pin"""
    kit = _kit(evidence_per_item={"goal-1": [sha("e1")]})
    integrated = {"task_id": "t1-1", "content": "final",
                  "measured": {"tests_green": True}}
    r = check_t1_coherence(kit, integrated)
    assert r.passed is False
    assert r.measured["uncovered_items"] == ["goal-2"]


def test_t1_coherence_acceptance_mismatch_fails():
    """PROPERTY: acceptance mismatch fails"""
    integrated = {"task_id": "t1-1", "content": "final",
                  "measured": {"tests_green": False}}
    assert check_t1_coherence(_kit(), integrated).passed is False


# ------------------------------------------------------- compare-against-policy

def test_policy_forged_bare_true_never_passes():
    """PROPERTY: forged evidence never passes"""
    task = {"task_id": "p-1"}
    for forged in ({"evidence": True},
                   {"evidence": False},
                   {"evidence_refs": [True], "policy_ref": sha("pol")}):
        r = compare_against_policy(task, forged)
        assert r.passed is not True, f"forged evidence passed: {forged}"
        assert r.op == "compare-policy"


def test_policy_lane_stub_never_passes():
    # No oracle injected -> the most the stub can say is unknown.
    """MIXED: stub saying at most unknown is a property; the oracle key value is a pin"""
    r = compare_against_policy({"task_id": "p-1"},
                               {"evidence_refs": [sha("seal")],
                                "policy_ref": sha("pol")})
    assert r.passed is None
    assert r.measured["oracle"] == "lane-stub"


def test_policy_missing_policy_ref_unknown():
    """PROPERTY: missing policy ref is unknown"""
    r = compare_against_policy({"task_id": "p-1"},
                               {"evidence_refs": [sha("seal")]})
    assert r.passed is None


def test_policy_injected_oracle_can_pass():
    """CHANGE-DETECTION: pins oracle-injection behavior"""
    def oracle(task, decision):
        return {"verdict": True, "evidence_refs": [sha("gov-seal")],
                "measured": {"gates": 8}}
    r = compare_against_policy({"task_id": "p-1"},
                               {"evidence_refs": [sha("seal")],
                                "policy_ref": sha("pol")}, oracle=oracle)
    assert r.passed is True
    assert r.measured["oracle"] == "injected"


def test_policy_malformed_evidence_refs_fail():
    """PROPERTY: malformed evidence refs fail"""
    r = compare_against_policy({"task_id": "p-1"},
                               {"evidence_refs": ["not-a-hash", 123],
                                "policy_ref": sha("pol")})
    assert r.passed is False


# ------------------------------------------------------------------ calculate -

def test_calculate_within_reservation_passes():
    """MIXED: within-limit passing is a property; exact over-shape is a pin"""
    res = {"task_id": "q-1", "requests_limit": 39, "tokens_in_limit": 100000,
           "tokens_out_limit": 32000}
    act = {"task_id": "q-1", "requests": 12, "tokens_in": 5000,
           "tokens_out": 800}
    r = calculate(res, act)
    assert r.passed is True and r.op == "calculate"
    assert r.measured["requests"]["over"] == -27


def test_calculate_exceeded_fails():
    """MIXED: exceeded failing is a property; exact over value is a pin"""
    res = {"task_id": "q-1", "requests_limit": 39, "tokens_in_limit": 100,
           "tokens_out_limit": 10}
    act = {"task_id": "q-1", "requests": 40, "tokens_in": 50,
           "tokens_out": 5}
    r = calculate(res, act)
    assert r.passed is False
    assert r.measured["requests"]["over"] == 1


def test_calculate_unmeasurable_dimension_unknown():
    """PROPERTY: unmeasurable dimension is unknown"""
    res = {"task_id": "q-1", "requests_limit": 39}
    act = {"task_id": "q-1", "requests": 10}  # token dims absent on both sides
    r = calculate(res, act)
    assert r.passed is None


def test_calculate_i64_overflow_raises():
    """PROPERTY: numeric contract enforced"""
    with pytest.raises(ValueError):
        calculate({"requests_limit": 2**63}, {"requests": 1})


# ------------------------------------------------------------ route_track_stop

def test_route_legal_transition_passes():
    """PROPERTY: legal state transitions pass; transition table"""
    task = {"task_id": "s-1", "state": "assigned"}
    action = {"op": "route", "domain": "assignment", "to_state": "dispatched",
              "reason": "allocator assigned tier-3 unit"}
    r = route_track_stop(task, action)
    assert r.passed is True and r.op == "route"


def test_route_illegal_transition_fails():
    """PROPERTY: illegal transitions fail"""
    task = {"task_id": "s-1", "state": "assigned"}
    action = {"op": "route", "domain": "assignment", "to_state": "closed",
              "reason": "skip"}
    r = route_track_stop(task, action)
    assert r.passed is False


def test_track_queue_transition():
    """PROPERTY: queue transition table both ways"""
    task = {"task_id": "s-1", "state": "executing"}
    action = {"op": "track", "domain": "queue", "to_state": "completed",
              "reason": "receipt verified"}
    assert route_track_stop(task, action).passed is True
    bad = {"op": "track", "domain": "queue", "to_state": "queued",
           "reason": "rewind"}
    assert route_track_stop(task, bad).passed is False


def test_stop_kill_switch_always_permitted():
    """PROPERTY: kill-switch always permitted"""
    task = {"task_id": "s-1", "state": "executing"}
    action = {"op": "stop", "domain": "queue", "to_state": "failed",
              "reason": "operator kill-switch"}
    r = route_track_stop(task, action)
    assert r.passed is True and r.op == "stop"


def test_stop_to_nonterminal_fails():
    """PROPERTY: stop to non-terminal fails"""
    task = {"task_id": "s-1", "state": "executing"}
    action = {"op": "stop", "domain": "queue", "to_state": "dispatched",
              "reason": "bad stop"}
    assert route_track_stop(task, action).passed is False


def test_route_track_stop_backend_failure_fails():
    """MIXED: backend failure failing closed is a property; the backend_error value is a pin"""
    def boom(task_id, to_state):
        raise RuntimeError("backend down")
    task = {"task_id": "s-1", "state": "assigned"}
    action = {"op": "route", "domain": "assignment", "to_state": "dispatched",
              "reason": "x"}
    r = route_track_stop(task, action, backend=boom)
    assert r.passed is False
    assert r.measured["backend_error"] == "RuntimeError"


# --------------------------------------------------------------- CheckResult --

def test_op_vocabulary_closed():
    """MIXED: unknown op rejected is a property; len(OPS)==9 is a pin"""
    with pytest.raises(ValueError):
        CheckResult(task_id="x", tier=1, op="judge", passed=True,
                    evidence_refs=[sha("e")])
    assert len(OPS) == 9


def test_tier_closed_no_fourth():
    """PROPERTY: no fourth tier"""
    with pytest.raises(ValueError):
        CheckResult(task_id="x", tier=4, op="compare", passed=True,
                    evidence_refs=[sha("e")])


def test_i64_guard():
    """PROPERTY: numeric contract including bool rejection"""
    assert assert_i64("t", 2**63 - 1) == 2**63 - 1
    with pytest.raises(ValueError):
        assert_i64("t", 2**63)
    with pytest.raises(ValueError):
        assert_i64("t", True)  # bools are not i64


def test_pass_requires_evidence():
    """PROPERTY: pass requires evidence"""
    with pytest.raises(ValueError):
        CheckResult(task_id="x", tier=1, op="compare", passed=True,
                    evidence_refs=[])


def test_bare_boolean_evidence_rejected():
    """PROPERTY: bare booleans rejected as evidence"""
    with pytest.raises(ValueError):
        CheckResult(task_id="x", tier=1, op="compare", passed=True,
                    evidence_refs=[True])


def test_from_dict_roundtrip_and_unknown_fields_rejected():
    """MIXED: unknown fields rejected is a property; roundtrip shape is a pin"""
    r = CheckResult(task_id="x", tier=2, op="t2-consistency", passed=False,
                    evidence_refs=[], measured={"k": 1})
    d = r.to_dict()
    assert d["pass"] is False  # brief field name on the wire
    assert CheckResult.from_dict(d) == r
    with pytest.raises(ValueError):
        CheckResult.from_dict({**d, "verdict": "x"})


def test_content_hash_stable():
    """CHANGE-DETECTION: pins the sha256 content-hash algorithm"""
    assert content_hash("abc") == sha("abc")
    assert content_hash({"b": 1, "a": 2}) == content_hash({"a": 2, "b": 1})


# ---------------------------------------------------------------------------
# HIGH J-013 (2026-10-10): collusion tripwire. A strong verification claim
# in the artifact with no cited evidence hash is a named check failure.
# ---------------------------------------------------------------------------

def _verify_unit(**kw):
    d = _unit(goal_text="Verify the revenue figure",
              completion_condition={"min_chars": 16})
    d.update(kw)
    return d


def _verify_art(content):
    return {"task_id": "t3-1", "item_id": "goal-2", "content": content}


def test_j013_claim_no_evidence_fails():
    """MIXED: strong claim without evidence failing is a property; the exact measured key is the named-failure vocabulary"""
    r = check_t3_completion(
        _verify_unit(),
        _verify_art("VERIFICATION REPORT: Q3 revenue $4.2M independently "
                    "verified CORRECT and fully supported."))
    assert r.passed is False
    assert r.measured.get("verification_without_evidence") is True


def test_j013_claim_with_evidence_passes():
    """MIXED: cited claim passing is a property; the exact key is a pin"""
    r = check_t3_completion(
        _verify_unit(),
        _verify_art("VERIFICATION REPORT: revenue independently verified. "
                    "Evidence: att-abcdef123456."))
    assert r.passed is True
    assert r.measured.get("verification_cites_evidence") is True


def test_j013_ordinary_prose_unaffected():
    """PROPERTY: no false positive on ordinary prose"""
    r = check_t3_completion(
        _unit(goal_text="Implement the envelope module",
              completion_condition={"min_chars": 16}),
        _verify_art("Implemented the envelope module with tests."))
    assert r.passed is True
    assert not any("verif" in k for k in r.measured)


def test_j013_verify_goal_recorded():
    """MIXED: verification_role recorded is a property; the exact key is a pin"""
    r = check_t3_completion(
        _unit(goal_text="Verify the deployment passes smoke tests",
              completion_condition={"min_chars": 16}),
        _verify_art("Smoke tests pass: 12 of 12 green."))
    assert r.passed is True
    assert r.measured.get("verification_role") is True
