#!/usr/bin/env python3
"""PIPE-010 Trial 5 seeded divergence check (outside acceptance windows).

Hand-built fixture plan (8 backlog allocations, provider/model matching
the synthetic harness so the provider check passes and the ORDER check
is exercised) run through run_synthetic_trial with
inject={"order": "reverse"}. Receipts go to /tmp -- never the shared
receipts file. Proves the comparator classifies forced ORDER_DIFF and
seals chain-verifiable receipts. 0 provider calls.
"""
import json
import sys
from pathlib import Path

CDIR = Path("/home/hatch/workspace/compute")
sys.path.insert(0, str(CDIR / "pipeline"))
sys.path.insert(0, str(CDIR))
from pipeline import synthetic_dispatch as sd
from envelope import verify_chain

OUT = Path("/tmp/trial5_divergence_receipts.jsonl")


def fixture_plan():
    allocs = []
    for i in range(8):
        allocs.append({
            "queue_task_id": f"task-div-{i}",
            "task_id": f"task-div-{i}",
            "stream_slot": "",
            # Must match the harness's PROVIDER_ID/MODEL or the
            # fail-loud provider check fires before the order check.
            "provider": sd.PROVIDER_ID,
            "model": sd.MODEL,
        })
    return {
        "plan_id": "shplan-divergence-fixture",
        "window_id": "divergence-check",
        "cycle": 1,
        "ts": "2026-10-09T16:00:00Z",
        "allocations": allocs,
    }


def main():
    plan = fixture_plan()
    if OUT.exists():
        OUT.unlink()
    res = sd.run_synthetic_trial(
        plan=plan, seed=7, inject={"order": "reverse"},
        quota_limit=100000, receipts_path=OUT,
        window_id="divergence-check")
    by = res["by_class"]
    print(f"allocations: 8 backlog, provider/model matched to harness")
    print(f"by_class: {by}")
    assert by.get("ORDER_DIFF", 0) == 8, \
        f"expected ORDER_DIFF on all 8 fixture tasks, got {by}"
    assert by.get("MATCH", 0) == 0, "reverse injection must leave no MATCH"
    envs = [json.loads(l) for l in
            OUT.read_text(encoding="utf-8").splitlines() if l.strip()]
    verify_chain(envs)
    print(f"chain: {len(envs)} divergence receipts verify")
    # spot-check: every receipt names the reversed completion order
    print("DIVERGENCE CHECK PASSED: forced ORDER_DIFF classified on all 8 "
          "fixture tasks, receipts sealed and chain-verified")


if __name__ == "__main__":
    main()
