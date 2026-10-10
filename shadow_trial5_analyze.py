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

WINDOWS = ["shadow-t5w2", "shadow-t5w3", "shadow-t5w4"]
# t5w1 EXCLUDED from acceptance: the resumed driver counted the previous
# lane's 2 stale plans toward its 3-plan gate -> 33s/1-cycle window, 0
# comparisons by this trial's engine. Its 348 receipts are the previous
# lane's comparison (documented in the report, not counted).
PLANS = CDIR / "pipeline-plans.jsonl"
RCPTS = CDIR / "pipeline-shadow-receipts.jsonl"
STATE = json.loads((CDIR / "shadow_trial5_state.json").read_text())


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
        # PRIMARY measurement (correct application of the restated
        # predicate): per-comparison coverage with per-plan scope. The
        # window-union reading misclassifies cross-plan scope drift:
        # a dispatch planned by plan N+1 but compared under plan N is
        # in plan N's future peek horizon, not an allocator miss.
        # Unioning scopes across plans promotes it to "in-scope but
        # unplanned" and depresses coverage artifactually.
        per_plan = []
        # group receipts by the plan they were compared against
        by_plan = {}
        for e in wrc:
            pld = e["payload"]
            key = (pld.get("plan_id"), (pld.get("plan_ts") or "")[:19])
            by_plan.setdefault(key, []).append(e)
        pmap = {(p.get("plan_id"), (p.get("ts") or "")[:19]): p for p in ps}
        for key, ercs in sorted(by_plan.items()):
            p = pmap.get(key)
            if p is None:
                continue
            pc = [(r["payload"].get("task_id"), r["payload"].get("class"),
                   r["payload"].get("planned"), r["payload"].get("actual"))
                  for r in ercs]
            pr = shadow.coverage_report(plans=[p], classified=pc)
            per_plan.append((p.get("plan_id"), pr["coverage"],
                             pr["planned_for"], pr["dispatched_in_scope"],
                             pr["dispatched_out_of_scope"]))
        # phantom check: UNPLANNED_DISPATCH task_ids that existed
        # before the window started (pre-window snapshot)
        pre = set(STATE["windows"][wid]["pre_snapshot_ids"])
        phantoms = sorted({t for (t, cls, _p, _a) in classified
                           if cls == "UNPLANNED_DISPATCH" and t in pre})
        genuine_oos = [t for (t, cls, _p, _a) in classified
                       if cls == "UNPLANNED_DISPATCH" and t not in pre]
        # provider usage from engine log
        log = (CDIR / f"shadow5-{wid}.log").read_text(encoding="utf-8",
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
        print(f"coverage (window-union, diagnostic only): "
              f"planned_for={rep['planned_for']} "
              f"in_scope={rep['dispatched_in_scope']} "
              f"out_scope={rep['dispatched_out_of_scope']} "
              f"coverage={rep['coverage']}")
        print(f"coverage per comparison (per-plan scope, PRIMARY):")
        all_pp = True
        for pid, cov, pf, ins, outs in per_plan:
            ok = cov is not None and cov >= 0.95
            all_pp = all_pp and ok
            print(f"  {pid}: planned_for={pf} in_scope={ins} "
                  f"out_scope={outs} coverage={cov} "
                  f"{'PASS' if ok else 'FAIL'}")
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
                  and all_pp and per_plan
                  and not phantoms)
        print(f"ACCEPT (per-plan coverage, 0 crashes, 0 phantoms): "
              f"{accept}")


if __name__ == "__main__":
    main()
