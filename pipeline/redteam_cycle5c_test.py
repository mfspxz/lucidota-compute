"""RED-TEAM cycle 5 lane 5C — tier-2 bundle merge gates.

Attacks vs check_t2_consistency (checks.py) and group_related
(partition.py). Fake/virtual only, 0 provider calls.

Defects fixed this cycle:
  C5C-001 [HIGH]   zero-member bundle vacuous pass (inert gate)
  C5C-002 [MEDIUM] non-serializable artifact content -> raw TypeError
  C5C-003 [MEDIUM] non-dict artifact measured -> raw AttributeError
  C5C-004 [MEDIUM] within-comparison over zero values -> max() ValueError
  C5C-005 [HIGH]   group_related silently dropped dangling depends_on
                   targets (deleted member / stale t3_units)

Behavior locks (verified deterministic, must keep holding):
  dangling item_ids -> fail with missing_items named (never vacuous pass)
  within boundary exact: spread == bound passes, spread == bound+1 fails
  duplicate item_ids deduped (set membership), deterministic
  10k member refs bounded + deterministic
  5000-goal group -> 1 bundle, sorted goal_ns, bounded
  bundle ids namespaced by work_order_id
"""

import time

import pytest

from checks import check_t2_consistency
from partition import group_related, partition_checklist


# ---------------------------------------------------------------------------
# check_t2_consistency
# ---------------------------------------------------------------------------

def _art(item_id, **measured):
    return {"task_id": "t2-1", "item_id": item_id,
            "content": f"body-{item_id}", "measured": measured}


def _within_bundle(bound, key="m"):
    return {"task_id": "t2-1", "item_ids": ["a", "b"],
            "comparisons": [{"key": key, "kind": "within", "bound": bound}]}


def test_c5c_within_spread_eq_bound():
    # Boundary pinned: spread == bound -> pass (by design).
    arts = [_art("a", m=0), _art("b", m=10)]
    r = check_t2_consistency(_within_bundle(10), arts)
    assert r.passed is True
    assert r.measured["comparison:m:spread"] == 10


def test_c5c_within_spread_over_bound():
    # Boundary pinned: spread == bound+1 -> fail. Exact, ints only.
    arts = [_art("a", m=0), _art("b", m=11)]
    r = check_t2_consistency(_within_bundle(10), arts)
    assert r.passed is False
    assert r.measured["comparison:m:spread"] == 11


def test_c5c_within_float_bound_rejected():
    # Bound is i64-only; a float bound is a schema violation, not a guess.
    with pytest.raises(ValueError):
        check_t2_consistency(_within_bundle(10.0),
                             [_art("a", m=0), _art("b", m=5)])


def test_c5c_dangling_item_id_fails():
    # C5C probe: t3_result_ref pointing at a nonexistent unit id ->
    # fail-closed with the ref named, never a vacuous pass.
    bundle = {"task_id": "t2-1", "item_ids": ["a", "ghost"],
              "comparisons": []}
    r = check_t2_consistency(bundle, [_art("a")])
    assert r.passed is False
    assert r.measured["missing_items"] == ["ghost"]


def test_c5c_dangling_no_artifacts_fails():
    # Dangling ref + zero artifacts: fail, not pass, not a crash.
    bundle = {"task_id": "t2-1", "item_ids": ["ghost"],
              "comparisons": []}
    r = check_t2_consistency(bundle, [])
    assert r.passed is False
    assert r.measured["missing_items"] == ["ghost"]


def test_c5c_zero_member_bundle_fails():
    # C5C-001: zero declared members + a consumed artifact used to pass
    # vacuously (inert gate). Now fail-closed.
    bundle = {"task_id": "t2-1", "item_ids": [], "comparisons": []}
    r = check_t2_consistency(bundle, [_art("a")])
    assert r.passed is False
    assert r.measured["reason"] == "no member items declared"


def test_c5c_zero_member_empty_fails():
    # Zero members + zero artifacts: clean fail (was an accidental
    # ValueError from the CheckResult constructor).
    bundle = {"task_id": "t2-1", "item_ids": [],
              "comparisons": [{"key": "k", "kind": "agree"}]}
    r = check_t2_consistency(bundle, [])
    assert r.passed is False


def test_c5c_dup_item_ids_deduped():
    # Duplicate member refs: counted once (set membership), deterministic.
    bundle = {"task_id": "t2-1", "item_ids": ["a", "a", "b"],
              "comparisons": [{"key": "m", "kind": "within", "bound": 10}]}
    r = check_t2_consistency(bundle, [_art("a", m=0), _art("b", m=5)])
    assert r.passed is True
    assert r.measured["missing_items"] == []
    # And a duplicate does not excuse a genuinely missing member.
    bundle2 = {"task_id": "t2-1", "item_ids": ["a", "a", "c"],
               "comparisons": []}
    r2 = check_t2_consistency(bundle2, [_art("a")])
    assert r2.passed is False
    assert r2.measured["missing_items"] == ["c"]


def test_c5c_10000_refs_bounded():
    # Oversized bundle: bounded time, no hang, no OOM, deterministic.
    n = 10000
    bundle = {"task_id": "t2-1",
              "item_ids": [f"u{i}" for i in range(n)],
              "comparisons": [{"key": "m", "kind": "within", "bound": 5}]}
    arts = [{"task_id": "t2-1", "item_id": f"u{i}",
             "content": f"c{i}", "measured": {"m": i % 3}}
            for i in range(n)]
    t0 = time.time()
    r1 = check_t2_consistency(bundle, arts)
    dt1 = time.time() - t0
    t0 = time.time()
    r2 = check_t2_consistency(bundle, arts)
    dt2 = time.time() - t0
    assert r1.passed is True
    assert dt1 < 5.0 and dt2 < 5.0
    assert r1.to_dict() == r2.to_dict()


def test_c5c_nonserial_content_rejected():
    # C5C-002: hostile content (non-JSON-serializable) -> named ValueError,
    # never a raw TypeError from the codec.
    art = {"task_id": "t2-1", "item_id": "a",
           "content": {"x": object()}, "measured": {}}
    bundle = {"task_id": "t2-1", "item_ids": ["a"], "comparisons": []}
    with pytest.raises(ValueError, match="not JSON-serializable"):
        check_t2_consistency(bundle, [art])


def test_c5c_measured_nondict_rejected():
    # C5C-003: measured of the wrong type -> named ValueError, never a raw
    # AttributeError.
    art = {"task_id": "t2-1", "item_id": "a",
           "content": "c", "measured": [1, 2]}
    bundle = {"task_id": "t2-1", "item_ids": ["a"],
              "comparisons": [{"key": "k", "kind": "agree"}]}
    with pytest.raises(ValueError, match="measured: dict required"):
        check_t2_consistency(bundle, [art])


def test_c5c_agree_bad_value_rejected():
    # Non-serializable measured value under agree -> named rejection.
    art = {"task_id": "t2-1", "item_id": "a",
           "content": "c", "measured": {"k": {1, 2}}}
    bundle = {"task_id": "t2-1", "item_ids": ["a"],
              "comparisons": [{"key": "k", "kind": "agree"}]}
    with pytest.raises(ValueError, match="not JSON-serializable"):
        check_t2_consistency(bundle, [art])


def test_c5c_within_empty_arts_no_crash():
    # C5C-004: members declared but no artifacts at all -> missing members
    # fail the gate; the comparison degrades to unknown instead of
    # crashing in max().
    bundle = {"task_id": "t2-1", "item_ids": ["a"],
              "comparisons": [{"key": "m", "kind": "within", "bound": 5}]}
    r = check_t2_consistency(bundle, [])
    assert r.passed is False
    assert r.measured["missing_items"] == ["a"]
    assert r.measured["comparison:m"] == "unmeasurable"


def test_c5c_undeclared_artifact_counts():
    # Artifacts not declared in item_ids still participate in comparisons
    # (they can only fail the check, never smuggle a pass); evidence binds.
    bundle = {"task_id": "t2-1", "item_ids": ["a"],
              "comparisons": [{"key": "k", "kind": "agree"}]}
    ok = check_t2_consistency(bundle, [_art("a", k=1), _art("zzz", k=1)])
    assert ok.passed is True and len(ok.evidence_refs) == 2
    bad = check_t2_consistency(bundle, [_art("a", k=1), _art("zzz", k=2)])
    assert bad.passed is False


# ---------------------------------------------------------------------------
# group_related
# ---------------------------------------------------------------------------

def _goal(n, **kw):
    g = {"n": n, "type": "generic", "title": f"g{n}", "body": "b",
         "depends_on": [], "group": None, "done_when": None}
    g.update(kw)
    return g


def test_c5c_5000_goal_group_bounded():
    # 5000 goals in one group: one bundle, sorted goal_ns, bounded,
    # deterministic.
    pw = {"work_order_id": "wo-big",
          "goals": [_goal(n, group="mega") for n in range(1, 5001)]}
    t0 = time.time()
    b1 = group_related(pw, [])
    dt1 = time.time() - t0
    b2 = group_related(pw, [])
    assert len(b1) == 1
    assert len(b1[0]["goal_ns"]) == 5000
    assert b1[0]["goal_ns"] == sorted(b1[0]["goal_ns"])
    assert dt1 < 10.0
    assert b1[0]["bundle_id"] == b2[0]["bundle_id"]


def test_c5c_group_id_wo_namespaced():
    # Same group id + same goal numbers in different work orders ->
    # distinct bundle ids (collision only if work_order_id is absent).
    def pw_for(wo):
        return {"work_order_id": wo,
                "goals": [_goal(1, group="g"), _goal(2, group="g")]}
    b1 = group_related(pw_for("wo-1"), [])[0]["bundle_id"]
    b2 = group_related(pw_for("wo-2"), [])[0]["bundle_id"]
    assert b1 != b2


def test_c5c_dangling_dep_raises():
    # C5C-005: depends_on naming a goal absent from the work order is
    # silently dropped today -> the T2 check could pass without the dep's
    # evidence. Now fail-closed at partition time.
    pw = {"work_order_id": "wo-d",
          "goals": [_goal(1), _goal(2, depends_on=[99])]}
    units = partition_checklist(pw)
    with pytest.raises(ValueError, match="dangling"):
        group_related(pw, units)


def test_c5c_stale_t3_units_raises():
    # Member goal deleted between partition and check: the (pw, t3_units)
    # pair is inconsistent (dep target has no unit) -> fail-closed.
    pw = {"work_order_id": "wo-s",
          "goals": [_goal(1), _goal(2, depends_on=[1])]}
    with pytest.raises(ValueError, match="dangling"):
        group_related(pw, [])  # t3_units missing goal 1's unit


def test_c5c_str_dep_rejected():
    # depends_on entries must be i64 ints; a string dep is a schema
    # violation, never a silent drop.
    pw = {"work_order_id": "wo-t",
          "goals": [_goal(1), _goal(2, depends_on=["1"])]}
    with pytest.raises(ValueError, match="i64 ints"):
        group_related(pw, partition_checklist(pw))
