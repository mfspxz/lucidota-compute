"""PIPE-003 acceptance: Partition / Group ops + subdivision rule.

Run: cd ~/workspace/compute/pipeline && python3 -m pytest partition_test.py -q

Covers the brief acceptance criteria:
- determinism: repeated runs -> identical partition_hash
- non-subdivisible oversized goal -> one unit + oversize reported
- subdivisible oversized goal -> deterministic sub-units (N.a, N.b, ...)
- dependent goal -> Tier 2, never Tier 3
- grouped goals -> single bundle
- synthetic 6-goal demo -> exactly 3 T3 units + 2 T2 bundles
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pytest

from goaltypes import GoalType
from partition import (
    SCHEMA_ASSIGNMENT,
    can_standalone,
    estimate_tokens,
    group_related,
    maybe_subdivide,
    partition_checklist,
    partition_hash,
)


# ---
# Fixtures
# ---

def make_goal(n, type="generic", title=None, body="body", depends_on=None,
              group=None, done_when=None, context_refs=None):
    goal = {
        "n": n,
        "type": type,
        "title": title or f"Goal {n}",
        "body": body,
        "depends_on": list(depends_on) if depends_on else [],
        "group": group,
        "done_when": done_when,
    }
    if context_refs is not None:
        goal["context_refs"] = list(context_refs)
    return goal


def make_pw(goals, work_order_id="wo-test-order-001", registry=None,
            constraints=None):
    pw = {
        "schema": "lucidota-sched/1#typed-work-order",
        "work_order_id": work_order_id,
        "objective": "synthetic fixture objective",
        "development_rules": "preserve existing work",
        "goals": goals,
    }
    manifest = {}
    if registry is not None:
        manifest["goal_type_registry"] = registry
    if constraints is not None:
        manifest["metadata"] = {"partition_constraints": constraints}
    if manifest:
        pw["manifest"] = manifest
    return pw


GENERIC_REGISTRY = [{"goal_type": "generic", "subdivision_permitted": False}]


def demo_pw():
    """The brief's synthetic 6-goal demo work order."""
    goals = [
        make_goal(1, body="inspect the provider adapter interfaces"),
        make_goal(2, body="document the adapter call contracts"),
        make_goal(3, body="X" * 5000),  # oversized, non-subdivisible
        make_goal(4, group="g1", depends_on=[1], done_when="check-g1-a"),
        make_goal(5, group="g1", depends_on=[2], done_when="check-g1-b"),
        make_goal(6, depends_on=[1]),  # singleton dependent
    ]
    return make_pw(goals, registry=GENERIC_REGISTRY,
                   constraints={"max_input_bytes": 1000})


# ---
# maybe_subdivide
# ---

def test_no_subdivide_when_type_forbids():
    """PROPERTY: type contract honored"""
    gtype = GoalType("generic", False, "atomic")
    goal = make_goal(1, body="Y" * 5000)
    out = maybe_subdivide(goal, gtype, {"max_input_bytes": 100})
    assert out == [goal]
    assert len(out) == 1


def test_no_subdivide_when_under_limit():
    """PROPERTY: under-limit goals never subdivide"""
    gtype = GoalType("longform", True, "splittable")
    goal = make_goal(1, body="short body")
    assert maybe_subdivide(goal, gtype, {"max_input_bytes": 1000}) == [goal]


def test_no_subdivide_without_constraints():
    """PROPERTY: no constraints means no subdivision"""
    gtype = GoalType("longform", True, "splittable")
    goal = make_goal(1, body="Z" * 10000)
    assert maybe_subdivide(goal, gtype, {}) == [goal]


def test_subdivide_paragraphs():
    """MIXED: lossless subdivision is a property; exact naming, sha, and counts are pins"""
    gtype = GoalType("longform", True, "splittable")
    paras = ["p%d-" % i + "x" * 150 for i in range(3)]  # ~154 B each
    goal = make_goal(1, body="\n\n".join(paras))
    first = maybe_subdivide(goal, gtype, {"max_input_bytes": 200})
    second = maybe_subdivide(goal, gtype, {"max_input_bytes": 200})
    assert len(first) == 3
    assert [s["goal_ref"] for s in first] == ["1.a", "1.b", "1.c"]
    assert first == second  # stable order, identical output
    for s in first:
        assert len(s["sub_sha256"]) == 64
        assert s["n"] == 1  # parent number retained
    # lossless: chunks rejoin to the original paragraphs
    assert "\n\n".join(s["body"] for s in first) == "\n\n".join(paras)


def test_subdivide_hard_slice():
    """MIXED: lossless slicing is a property; naming is a pin"""
    gtype = GoalType("longform", True, "splittable")
    goal = make_goal(2, body="Q" * 1000)
    out = maybe_subdivide(goal, gtype, {"max_input_bytes": 100})
    assert len(out) == 10
    assert "".join(s["body"] for s in out) == "Q" * 1000  # lossless
    assert [s["goal_ref"] for s in out][0] == "2.a"


def test_subdivide_token_budget():
    """PROPERTY: token budget honored"""
    gtype = GoalType("longform", True, "splittable")
    goal = make_goal(1, body="W" * 400)  # ~100 estimated tokens
    out = maybe_subdivide(goal, gtype, {"max_input_tokens": 10})
    assert len(out) > 1
    for s in out:
        assert estimate_tokens(s["body"]) <= 10


def test_undeclared_type_atomic():
    """PROPERTY: undeclared type stays atomic"""
    pw = make_pw([make_goal(1, type="mystery", body="M" * 5000)])
    units = partition_checklist(pw)
    assert len(units) == 1
    assert units[0]["goal_n"] == 1
    assert "oversize" not in units[0]  # no constraints -> no limit -> no report


# ---
# can_standalone
# ---

def test_can_standalone_true():
    """PROPERTY: standalone decision rule"""
    pw = make_pw([make_goal(1), make_goal(2)])
    assert can_standalone(make_goal(1), pw) is True


def test_standalone_false_on_dep():
    """PROPERTY: dependencies are never standalone"""
    pw = make_pw([make_goal(1), make_goal(2, depends_on=[1])])
    assert can_standalone(pw["goals"][1], pw) is False


def test_can_standalone_false_with_group():
    """PROPERTY: grouped goals are never standalone"""
    pw = make_pw([make_goal(1, group="g1")])
    assert can_standalone(pw["goals"][0], pw) is False


def test_standalone_false_bad_ref():
    """PROPERTY: dangling refs are never standalone"""
    pw = make_pw([make_goal(1)])
    goal = make_goal(1, context_refs=["goal:99"])
    assert can_standalone(goal, pw) is False
    goal2 = make_goal(1, context_refs=["some-free-text-ref"])
    assert can_standalone(goal2, pw) is False


def test_standalone_true_good_refs():
    """PROPERTY: good refs stay standalone"""
    pw = make_pw([make_goal(1), make_goal(2)])
    goal = make_goal(2, context_refs=["goal:1", "objective", "development_rules"])
    assert can_standalone(goal, pw) is True


# ---
# partition_checklist — the 6-goal demo
# ---

def test_demo_exactly_3_t3_units():
    """MIXED: structural outcome is a property; exact counts and id shapes are pins"""
    units = partition_checklist(demo_pw())
    assert len(units) == 3
    assert [u["goal_n"] for u in units] == [1, 2, 3]
    for u in units:
        assert u["schema"] == SCHEMA_ASSIGNMENT
        assert u["tier"] == 3
        assert u["unit_id"].startswith("t3-") and len(u["unit_id"]) == 15
        assert u["work_order_id"] == "wo-test-order-001"


def test_demo_dependent_goal_never_in_t3():
    """PROPERTY: dependent goals never in T3"""
    units = partition_checklist(demo_pw())
    assert {u["goal_n"] for u in units} == {1, 2, 3}  # goals 4,5,6 absent


def test_demo_oversize_reported():
    """MIXED: oversize reported verbatim is a property; field names are pins"""
    units = partition_checklist(demo_pw())
    big = next(u for u in units if u["goal_n"] == 3)
    assert big["oversize"]["reported"] is True
    assert big["oversize"]["input_size"] == 5000
    assert big["oversize"]["limit"] == 1000
    assert big["inputs"]["body"] == "X" * 5000  # verbatim, not truncated


def test_demo_determinism_hash_stable():
    """PROPERTY: partition deterministic"""
    pw = demo_pw()
    hashes = set()
    for _ in range(3):
        units = partition_checklist(pw)
        bundles = group_related(pw, units)
        hashes.add(partition_hash(units, bundles))
    assert len(hashes) == 1


# ---
# group_related — the 6-goal demo
# ---

def test_demo_exactly_2_t2_bundles():
    """MIXED: structural outcome is a property; exact counts and id shapes are pins"""
    pw = demo_pw()
    bundles = group_related(pw, partition_checklist(pw))
    assert len(bundles) == 2
    for b in bundles:
        assert b["schema"] == SCHEMA_ASSIGNMENT
        assert b["tier"] == 2
        assert b["bundle_id"].startswith("t2-") and len(b["bundle_id"]) == 15


def test_demo_grouped_goals_single_bundle():
    """MIXED: grouped goals forming one bundle is a property; exact goal lists are pins"""
    pw = demo_pw()
    bundles = group_related(pw, partition_checklist(pw))
    g1 = next(b for b in bundles if b["group_id"] == "g1")
    assert g1["goal_ns"] == [4, 5]
    single = next(b for b in bundles if b["group_id"] is None)
    assert single["goal_ns"] == [6]


def test_demo_bundle_t3_refs():
    """PROPERTY: bundles reference their dependency units"""
    pw = demo_pw()
    units = partition_checklist(pw)
    bundles = group_related(pw, units)
    unit_by_n = {u["goal_n"]: u["unit_id"] for u in units}
    g1 = next(b for b in bundles if b["group_id"] == "g1")
    # goals 4 and 5 depend on T3 goals 1 and 2
    assert unit_by_n[1] in g1["t3_result_refs"]
    assert unit_by_n[2] in g1["t3_result_refs"]
    single = next(b for b in bundles if b["group_id"] is None)
    assert unit_by_n[1] in single["t3_result_refs"]


def test_demo_bundle_completion():
    """CHANGE-DETECTION: pins completion text"""
    pw = demo_pw()
    bundles = group_related(pw, partition_checklist(pw))
    g1 = next(b for b in bundles if b["group_id"] == "g1")
    assert "check-g1-a" in g1["completion"]
    assert "check-g1-b" in g1["completion"]


def test_depends_on_bundles_emitted():
    # Cross-bundle depends_on: bundle B (goals dep on bundle A's goals)
    # records A's bundle_id; T3-resolved deps and self-deps are excluded.
    """MIXED: dependency wiring is a property; exact wiring and determinism are pins"""
    goals = [
        make_goal(1, body="base"),                    # -> T3
        make_goal(2, depends_on=[1], group="g1"),    # -> bundle A {2}
        make_goal(3, depends_on=[2], group="g2"),    # -> bundle B {3}, dep A
        make_goal(4, depends_on=[2]),                # -> singleton {4}, dep A
    ]
    pw = make_pw(goals, registry=GENERIC_REGISTRY)
    bundles = group_related(pw, partition_checklist(pw))
    by_ns = {tuple(b["goal_ns"]): b for b in bundles}
    a, b, c = by_ns[(2,)], by_ns[(3,)], by_ns[(4,)]
    assert a["depends_on_bundles"] == []  # dep 1 resolved to a T3 unit
    assert b["depends_on_bundles"] == [a["bundle_id"]]
    assert c["depends_on_bundles"] == [a["bundle_id"]]
    # Deterministic: sorted and stable across runs.
    again = group_related(pw, partition_checklist(pw))
    by_ns2 = {tuple(x["goal_ns"]): x for x in again}
    assert by_ns2[(3,)]["depends_on_bundles"] == b["depends_on_bundles"]
    assert by_ns2[(3,)]["bundle_id"] == b["bundle_id"]


def test_subdivided_grouped_stays():
    """PROPERTY: grouped goal never becomes T3"""
    registry = [{"goal_type": "longform", "subdivision_permitted": True}]
    goals = [
        make_goal(1, body="standalone"),
        make_goal(2, type="longform", group="g9",
                  body="\n\n".join(["chunkable " * 30] * 6)),
    ]
    pw = make_pw(goals, registry=registry,
                 constraints={"max_input_bytes": 200})
    units = partition_checklist(pw)
    assert [u["goal_n"] for u in units] == [1]  # goal 2 grouped -> no T3 units
    bundles = group_related(pw, units)
    assert len(bundles) == 1
    assert bundles[0]["goal_ns"] == [2]


# ---
# Guards and edge cases
# ---

def test_i64_guard_rejects():
    """PROPERTY: numeric contract enforced"""
    pw = make_pw([make_goal(2 ** 63)])
    with pytest.raises(ValueError, match="i64"):
        partition_checklist(pw)


def test_depends_on_cycle_does_not_hang():
    """PROPERTY: cycles become T2; never hang"""
    goals = [make_goal(1, depends_on=[2]), make_goal(2, depends_on=[1])]
    pw = make_pw(goals, registry=GENERIC_REGISTRY)
    units = partition_checklist(pw)
    assert units == []  # cyclic goals are non-standalone -> Tier 2
    bundles = group_related(pw, units)
    assert len(bundles) == 2  # two singleton bundles
    assert sorted(b["goal_ns"][0] for b in bundles) == [1, 2]


def test_empty_work_order():
    """MIXED: empty in empty out is a property; hash length is a pin"""
    pw = make_pw([], registry=GENERIC_REGISTRY)
    units = partition_checklist(pw)
    bundles = group_related(pw, units)
    assert units == [] and bundles == []
    assert len(partition_hash(units, bundles)) == 64


def test_partition_hash_changes_with_content():
    """PROPERTY: hash is content-sensitive"""
    pw = demo_pw()
    h1 = partition_hash(partition_checklist(pw), group_related(pw, partition_checklist(pw)))
    pw2 = demo_pw()
    pw2["goals"][0]["title"] = "different title"
    h2 = partition_hash(partition_checklist(pw2), group_related(pw2, partition_checklist(pw2)))
    assert h1 != h2


def test_t3_carries_deterministic_flags():
    # MED 2026-10-10: deterministic/artifact_file ride the goal dict into
    # the T3 assignment so the driver can honor them at dispatch.
    """MIXED: deterministic flags carried is a property; field names are pins"""
    from workorder import parse_workorder
    text = (
        "Objective: det carry.\n\n"
        "Development rules:\n- d.\n\n"
        "Goal 1 [implement]: hand code.\n"
        "Deterministic: true\n"
        "Artifact-File: src/hand.py\n"
        "Done-When: exists\n\n"
        "Goal 2 [implement]: normal code.\n"
        "Done-When: exists\n"
    )
    pw, errors = parse_workorder(text, created_by="test")
    assert errors == []
    units = partition_checklist(pw.to_dict())
    assert len(units) == 2
    det = next(u for u in units if u["goal_n"] == 1)
    norm = next(u for u in units if u["goal_n"] == 2)
    assert det["deterministic"] is True
    assert det["artifact_file"] == "src/hand.py"
    assert norm["deterministic"] is False
    assert norm["artifact_file"] is None
