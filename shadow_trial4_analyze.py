#!/usr/bin/env python3
"""PIPE-010 Trial 4 analysis: per-window acceptance on clean numbers.

Reads plans + receipts, reconstructs coverage via coverage_report,
phantom-checks UNPLANNED_DISPATCH against pre-window snapshots,
verifies receipt chain per segment, extracts provider usage from
engine logs. Prints a report-ready summary.
"""
import json
import re
import sys
from pathlib import Path

CDIR = Path("/home/hatch/workspace/compute")
sys.path.insert(0, str(CDIR / "pipeline"))
sys.path.insert(0, str(CDIR))
import shadow
from envelope import verify_chain, EnvelopeError

WINDOWS = ["shadow-t4cw1", "shadow-t4cw2", "shadow-t4cw3"]
PLANS = CDIR / "pipeline-plans.jsonl"
RCPTS = CDIR / "pipeline-shadow-receipts.jsonl"
STATE = json.loads((CDIR / "shadow_trial4_state.json").read_text())


def main():
    plans = [json.loads(l) for l in PLANS.read_text(encoding="utf-8")
             .splitlines() if l.strip()]
    envs = [json.loads(l) for l in RCPTS.read_text(encoding="utf-8")
            .splitlines() if l.strip()]
    print(f"total envelopes in receipts file: {len(envs)}")

    # per-segment chain verification (another lane's w-10k writes
    # restart the chain mid-file; each segment must verify clean)
    bounds = ([0] + [i for i, e in enumerate(envs)
                     if e.get("prev_hash") == "GENESIS" and i != 0]
              + [len(envs)])
    all_ok = True
    for s in range(len(bounds) - 1):
        seg = envs[bounds[s]:bounds[s + 1]]
        try:
            verify_chain(seg)
            st = "OK"
        except EnvelopeError as ex:
            st = f"FAIL: {ex}"
            all_ok = False
        print(f"segment {s}: idx {bounds[s]}..{bounds[s+1]-1} "
              f"n={len(seg)} {st}")
    print("chain: ALL SEGMENTS VERIFY" if all_ok
          else "chain: SEGMENT FAILURE (see above)")

    for wid in WINDOWS:
        ps = [p for p in plans if p.get("window_id") == wid]
        wrc = [e for e in envs
               if isinstance(e.get("payload"), dict)
               and e["payload"].get("window_id") == wid]
        crashes = sum(p.get("allocator_crashes", 0) for p in ps)
        counts = {}
        classified = []
        for e in wrc:
            pl = e["payload"]
            cls = pl.get("class")
            counts[cls] = counts.get(cls, 0) + 1
            classified.append((pl.get("task_id"), cls,
                               pl.get("planned"), pl.get("actual")))
        rep = shadow.coverage_report(plans=ps, classified=classified)
        # phantom check: UNPLANNED_DISPATCH task_ids that existed
        # before the window started (pre-window snapshot)
        pre = set(STATE["windows"][wid]["pre_snapshot_ids"])
        phantoms = sorted({t for (t, cls, _p, _a) in classified
                           if cls == "UNPLANNED_DISPATCH" and t in pre})
        genuine_oos = [t for (t, cls, _p, _a) in classified
                       if cls == "UNPLANNED_DISPATCH" and t not in pre]
        # provider usage from engine log
        log = (CDIR / f"shadow4-{wid}.log").read_text(encoding="utf-8",
                                                      errors="replace")
        m = re.search(r"BURN ENGINE stopped counts=(\{.*\})", log)
        counts_line = m.group(1) if m else "NOT FOUND"
        rl = len(re.findall(r"rate_limited", log))
        nvidia_paused = "nvidia_paused=True" in log or \
            "initialize paused" in log or "paused from persisted" in log
        print(f"\n=== {wid} ===")
        print(f"plans={len(ps)} crashes={crashes} rc="
              f"{STATE['windows'][wid].get('rc')}")
        print(f"receipts={len(wrc)} classes={counts}")
        print(f"coverage: planned_for={rep['planned_for']} "
              f"in_scope={rep['dispatched_in_scope']} "
              f"out_scope={rep['dispatched_out_of_scope']} "
              f"coverage={rep['coverage']}")
        print(f"phantoms (UNPLANNED_DISPATCH in pre-window snapshot): "
              f"{len(phantoms)}")
        if phantoms:
            print(f"  e.g. {phantoms[:5]}")
        print(f"genuine out-of-scope UNPLANNED_DISPATCH: "
              f"{len(genuine_oos)}")
        print(f"engine counts: {counts_line}")
        print(f"'rate_limited' mentions in log: {rl}")
        cov = rep["coverage"]
        accept = (len(ps) >= 3 and crashes == 0
                  and cov is not None and cov >= 0.95
                  and not phantoms)
        print(f"ACCEPT: {accept}")


if __name__ == "__main__":
    main()
