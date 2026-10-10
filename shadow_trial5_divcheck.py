#!/usr/bin/env python3
"""Trial-5 seeded divergence check: force ORDER_DIFF via harness injection.

Takes a real trial-4 plan fixture, rewrites backlog alloc provider/model
to the synthetic harness's identity (so the provider rule does not fire
first), runs run_synthetic_trial with inject={"order": "reverse"},
receipts to /tmp (never the shared file). Asserts per-task:
class == ORDER_DIFF iff the task's completion rank changed vs plan rank.
"""
import copy
import json
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

CDIR = Path("/home/hatch/workspace/compute")
sys.path.insert(0, str(CDIR / "pipeline"))
sys.path.insert(0, str(CDIR))
from pipeline import synthetic_dispatch as sd
from pipeline import shadow

PLANS = CDIR / "pipeline-plans.jsonl"


def main():
    plan = None
    for line in PLANS.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        if r.get("window_id") == "shadow-t4cw1" and r.get("cycle") == 1:
            plan = r
            break
    assert plan, "fixture plan not found"
    plan = copy.deepcopy(plan)
    # Align provider identity so the ORDER rule (not provider-first)
    # is what the injection exercises.
    n_backlog = 0
    for a in plan["allocations"]:
        if not a.get("stream_slot"):
            a["provider"] = sd.PROVIDER_ID
            a["model"] = sd.MODEL
            n_backlog += 1
    print(f"fixture: {plan['plan_id']} backlog_allocs={n_backlog}")
    assert n_backlog > 0

    with tempfile.TemporaryDirectory() as td:
        rcpts_path = Path(td) / "div-rcpts.jsonl"
        res = sd.run_synthetic_trial(
            plan=plan, seed=11, quota_limit=100000,
            inject={"order": "reverse"},
            window_id="div-check", receipts_path=rcpts_path,
            now_fn=lambda: datetime(2026, 10, 9, 16, 30,
                                    tzinfo=timezone.utc))
        # receipts sealed + chain-verifiable (tmp file, tmp chain)
        from envelope import verify_chain
        envs = [json.loads(l) for l in rcpts_path.read_text(
            encoding="utf-8").splitlines() if l.strip()]
        verify_chain(envs)
        n_envs = len(envs)
    by_class = res["by_class"]
    print(f"by_class={by_class}")
    print(f"coverage={res['coverage']['coverage']} "
          f"(planned_for={res['coverage']['planned_for']}, "
          f"in_scope={res['coverage']['dispatched_in_scope']})")

    # Expected: backlog actuals in reversed completion order. Rank
    # changes for all but the pivot (odd N). Stream -> MATCH.
    backlog_order = [a.get("queue_task_id") or a.get("task_id")
                     for a in plan["allocations"] if not a.get("stream_slot")]
    n = len(backlog_order)
    expected_od = {backlog_order[i] for i in range(n)
                   if i != n - 1 - i}
    got_od = set()
    got_other = {}
    for r in res["receipts"]:
        pl = r["payload"]
        cls = pl["class"]
        if cls == "ORDER_DIFF":
            got_od.add(pl["task_id"])
        elif cls not in ("MATCH", "PLAN_UNEXECUTED"):
            got_other.setdefault(cls, []).append(pl["task_id"])
    print(f"ORDER_DIFF: got={len(got_od)} expected={len(expected_od)}")
    assert got_od == expected_od, (
        f"mismatch: only-in-got={sorted(got_od - expected_od)[:5]} "
        f"only-in-expected={sorted(expected_od - got_od)[:5]}")
    assert not got_other, f"unexpected classes: {got_other}"
    # coverage counts ORDER_DIFF as planned_for
    cov = res["coverage"]
    assert cov["planned_for"] == cov["dispatched_in_scope"], cov
    assert cov["coverage"] == 1.0, cov
    print(f"divergence check PASS: {len(got_od)} ORDER_DIFF, "
          f"{n_envs} receipts chain-verify (tmp, not shared file)")


if __name__ == "__main__":
    main()
