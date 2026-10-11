"""PIPE §13 end-to-end acceptance demo.

Synthetic plain-text work order -> parse_workorder -> partition_checklist /
group_related -> assemble_t1_kit -> assign_tiered / schedule_order ->
check_t3_completion -> check_t2_consistency -> check_t1_coherence.

Zero provider calls. Synthetic input only. This is the committed,
repeatable proof that the 3-tier flow works on a real work order.
"""

import hashlib

import pytest

from allocate import QuotaCoordinator, assemble_t1_kit, assign_tiered, schedule_order
from checks import check_t1_coherence, check_t2_consistency, check_t3_completion
from partition import group_related, partition_checklist
from workorder import TIER_VALIDATORS, parse_workorder, validate_parsed

RUN_ID = "run-demo-e2e-0001"

WORK_ORDER_TEXT = """Objective: Implement the specified scheduler improvement.

Development rules:
- Preserve existing work.
- Reuse the existing stack.
- Keep deterministic logic deterministic.
- Do not exceed assigned resource limits.

Goal 1 [inspect]: Inspect and document the existing provider adapter interfaces.
Done-When: adapter interface inventory recorded

Goal 2 [implement]: Implement bounded concurrent dispatch using the existing interfaces.
Depends-On: 1
Done-When: dispatch module passes its tests

Goal 3 [implement]: Add deterministic rate-limit enforcement.
Depends-On: 2
Group: limits
Done-When: rate limiter enforces the configured ceiling

Goal 4 [implement]: Add retry and interruption-recovery handling.
Group: limits
Done-When: retry rules recover interrupted work

Goal 5 [test]: Test concurrent execution, rate limits, retries and recovery.
Depends-On: 3, 4
Done-When: full test suite passes
"""


def _sha(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def _allow_all_governor():
    calls = []

    def fn(proposal):
        calls.append(proposal)
        return {
            "allowed": True,
            "governor_receipt_ref": "gov-demo-" + proposal["task_id"][-6:],
            "reason_code": None,
        }

    fn.calls = calls
    return fn


def _envelope(assignment_id: str, tier: int, context_scope: dict,
              completion_condition: str) -> dict:
    return {
        "schema": "lucidota-sched/1#worker-assignment-envelope",
        "assignment_id": assignment_id,
        "run_id": RUN_ID,
        "task_id": "task-" + assignment_id,
        "attempt_id": "att-" + assignment_id,
        "tier": tier,
        "envelope_id": "wre-" + assignment_id,
        "context_scope": context_scope,
        "completion_condition": completion_condition,
    }


def test_e2e_synthetic_workorder_three_tiers(tmp_path):
    # ---- 1. parse ------------------------------------------------------
    """CHANGE-DETECTION: end-to-end acceptance pin; pins exact partition and schedule outcomes"""
    pw, errors = parse_workorder(WORK_ORDER_TEXT, created_by="demo")
    assert pw is not None, f"parse failed: {errors}"
    assert errors == []

    ok, verrs = validate_parsed(pw)
    assert ok, f"validate_parsed failed: {verrs}"

    # Lane-1 parser surface: every TIER_VALIDATORS entry runs.
    assert set(TIER_VALIDATORS) == {"tier3_eligible", "validate_tiering"}
    for name, fn in sorted(TIER_VALIDATORS.items()):
        if name == "tier3_eligible":
            for g in pw.goals:
                fn(g)  # raises on contract violation; standalone rule
        else:
            tok, terrs = fn(pw)
            assert tok, f"{name} failed: {terrs}"

    pw_dict = pw.to_dict()
    assert len(pw_dict["goals"]) == 5

    # ---- 2. partition + group -------------------------------------------
    t3_units = partition_checklist(pw_dict)
    bundles = group_related(pw_dict, t3_units)

    # Goal 1 is standalone (no deps, no group) -> exactly one T3 unit.
    assert len(t3_units) == 1, [u["goal_ref"] for u in t3_units]
    assert t3_units[0]["goal_n"] == 1
    assert t3_units[0]["tier"] == 3

    # Goals 2..5 are non-standalone -> Tier 2: {2} singleton, {3,4} grouped,
    # {5} singleton.
    assert len(bundles) == 3, [b["goal_ns"] for b in bundles]
    assert sorted(b["goal_ns"] for b in bundles) == [[2], [3, 4], [5]]
    assert all(b["tier"] == 2 for b in bundles)

    # ---- 3. assign + schedule -------------------------------------------
    rules = [r for r in pw_dict["development_rules"]]
    t3_envs = [
        _envelope(u["unit_id"], 3,
                  {"item_id": u["goal_ref"], "rule_text": "; ".join(rules),
                   "inputs": u["inputs"],
                   "expected_output": u["output"]},
                  u["completion"])
        for u in t3_units
    ]
    t2_envs = [
        _envelope(b["bundle_id"], 2,
                  {"item_ids": [str(n) for n in b["goal_ns"]],
                   "shared_context": b["shared_context_refs"]},
                  b["completion"])
        for b in bundles
    ]
    for env, b in zip(t2_envs, bundles):
        # Canonical top-level keys (no key-mapping adapter): schedule_order
        # reads t3_result_refs and depends_on_bundles off the envelope
        # directly, exactly as partition.group_related emits them.
        env["bundle_id"] = b["bundle_id"]
        env["t3_result_refs"] = b["t3_result_refs"]
        env["depends_on_bundles"] = b["depends_on_bundles"]
    t2_ref_ids = [b["bundle_id"] for b in bundles]
    kit = assemble_t1_kit(
        pw_dict, t2_ref_ids, ["ev-demo-1"],
        specs_ref="sha256:" + _sha("specs"),
        constraints_ref="sha256:" + _sha("constraints"),
        run_id=RUN_ID,
    )

    coord = QuotaCoordinator(log_path=tmp_path / "quota.jsonl")
    gov = _allow_all_governor()
    refusals: list = []
    allocs = assign_tiered(t3_envs, t2_envs, kit, coord.snapshot(),
                           govern_fn=gov, coordinator=coord,
                           refusals_out=refusals)
    assert refusals == []
    assert len(allocs) == 5  # 1 T3 + 3 T2 + 1 T1
    tiers = sorted(a["tier"] for a in allocs)
    assert tiers == [1, 2, 2, 2, 3]
    assert all(a["governor_receipt_ref"].startswith("gov-demo-") for a in allocs)

    # Before any results: the Tier-3 unit is schedulable, plus Tier-2 bundles
    # whose wait-set is vacuously terminal. Inter-bundle ordering (one level):
    # bundle{3,4} waits on bundle{2}'s T3 refs ([u1]); bundle{5} depends on
    # bundle{3,4}, whose own T3 refs are empty, so its wait-set is vacuously
    # terminal and it schedules immediately. Waiting on a dep bundle's own
    # T2 result (transitive completion gating) is NOT implemented -- recorded
    # limitation, not silently fixed.
    sched0 = schedule_order(allocs, {})
    sched0_tiers = sorted(a["tier"] for a in sched0)
    assert sched0_tiers == [2, 3], sched0_tiers
    t3_alloc = [a for a in sched0 if a["tier"] == 3][0]
    waiting = [a for a in allocs if a not in sched0]
    assert len(waiting) == 3  # goal-2 bundle + goals-3,4 bundle + T1 kit
    assert {a["tier"] for a in waiting} == {1, 2}

    # ---- 4. Tier-3 check -------------------------------------------------
    t3_unit_id = t3_units[0]["unit_id"]
    t3_check_unit = {
        "task_id": t3_alloc["task_id"], "tier": 3, "item_id": t3_unit_id,
        "completion_condition": {"required_fields": ["content", "item_id"]},
    }
    t3_artifact = {
        "task_id": t3_alloc["task_id"], "item_id": t3_unit_id,
        "content": "adapter interface inventory recorded",
    }
    r3 = check_t3_completion(t3_check_unit, t3_artifact)
    assert r3.passed is True, r3.measured

    terminal = {t3_unit_id: r3.to_dict()}

    # ---- 5. Tier-2: goal-2 bundle gated on T3; others run in parallel ----
    # The goal-2 bundle becomes schedulable only after the T3 result lands.
    sched1 = schedule_order(allocs, terminal)
    sched1_tiers = sorted(a["tier"] for a in sched1)
    assert sched1_tiers == [2, 2, 2, 3], sched1_tiers
    g2 = [a for a in sched1
          if a["unit_ref"] in {b["bundle_id"] for b in bundles
                               if b["goal_ns"] == [2]}][0]
    assert g2 in sched1  # was waiting in sched0, now released by the T3 gate

    bundle_by_id = {b["bundle_id"]: b for b in bundles}
    alloc_by_unit = {a["unit_ref"]: a for a in allocs}
    t2_evidence: dict = {}
    for b in bundles:
        alloc = alloc_by_unit[b["bundle_id"]]
        member_ns = b["goal_ns"]
        artifacts = [
            {"task_id": alloc["task_id"],
             "item_id": f"goal-{n}",
             "content": f"synthetic output for goal {n}"}
            for n in member_ns
        ]
        bundle_check = {
            "task_id": alloc["task_id"],
            "item_ids": [a["item_id"] for a in artifacts],
            "comparisons": [],
        }
        r2 = check_t2_consistency(bundle_check, artifacts)
        assert r2.passed is True, (b["goal_ns"], r2.measured)
        terminal[b["bundle_id"]] = r2.to_dict()
        for a in artifacts:
            t2_evidence[f"goal-{a['item_id'].split('-')[1]}"] = [
                _sha(a["content"])]

    # ---- 6. Tier-1 becomes schedulable, then checked ----------------------
    sched2 = schedule_order(allocs, terminal)
    assert sorted(a["tier"] for a in sched2) == [1, 2, 2, 2, 3]
    t1_alloc = [a for a in sched2 if a["tier"] == 1][0]

    integrated_content = "integrated scheduler improvement: all 5 goals done"
    checklist = [f"{g['n']}: {g['title']}" for g in pw_dict["goals"]]
    ev_per_item = {}
    for item in checklist:
        n = item.split(":", 1)[0].strip()
        if n == "1":
            ev_per_item[item] = list(r3.evidence_refs)  # Tier-3 evidence
        else:
            ev_per_item[item] = list(t2_evidence.get(f"goal-{n}", []))
    assert all(ev_per_item[i] for i in checklist), "every item needs evidence"
    t1_check_kit = {
        "task_id": t1_alloc["task_id"],
        "tier2_refs": [{"check_id": bid, "outcome": "pass"}
                       for bid in t2_ref_ids],
        "evidence_per_item": ev_per_item,
        "checklist": checklist,
        "acceptance": {"expected_sha256": _sha(integrated_content)},
    }

    integrated = {"task_id": t1_alloc["task_id"],
                  "content": integrated_content}
    r1 = check_t1_coherence(t1_check_kit, integrated)
    assert r1.passed is True, r1.measured

    # ---- 7. terminal state ------------------------------------------------
    assert r1.passed is True and r3.passed is True
    assert len(terminal) == 4  # 1 T3 + 3 T2 check-result records
    print(f"\nDEMO OK: 5 goals -> 1 T3 unit + 3 T2 bundles + 1 T1 kit; "
          f"checks pass 1/1 T3, 3/3 T2, 1/1 T1; "
          f"quota consumed: {coord.snapshot()}")
