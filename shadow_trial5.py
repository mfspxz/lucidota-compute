#!/usr/bin/env python3
"""PIPE-010 Trial 5 driver: 3 STOPFILE-bounded SYNTHETIC shadow windows.

Trial 4 measured nothing (0 provider completions -> vacuous coverage).
Trial 5 runs the synthetic dispatch harness (compute@320c893): the fake
provider deterministically COMPLETES dispatches, so coverage is
measurable. Real lanes stay down; preflight smoke checks skipped;
0 real provider calls by construction.

Env per window: PIPELINE_MODE=shadow, PIPELINE_SYNTHETIC_DISPATCH=1,
PIPELINE_WINDOW_ID=shadow-t5w<N>. Optional: PIPELINE_SYNTHETIC_SEED,
PIPELINE_SYNTHETIC_CADENCE, PIPELINE_SYNTHETIC_QUOTA (defaults: 7,
1.0, 100000).

Resume-capable: state in shadow_trial5_state.json (real disk, not
/tmp). Each window: start engine, wait for 3 shadow plans for the
window id, create STOPFILE, wait for clean exit (rc=0 expected).
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

CDIR = Path("/home/hatch/workspace/compute")
STATE = CDIR / "shadow_trial5_state.json"
STOPFILE = CDIR / "burn.STOP"
PLANS = CDIR / "pipeline-plans.jsonl"
WINDOWS = ["shadow-t5w4"]  # t5w1 invalid (stale-plan gate defect,
# 33s/1-cycle; its receipts are the previous lane's) — excluded from
# acceptance. t5w2/t5w3 complete and clean; t5w4 is the third window.
POLL_S = 15
WINDOW_DEADLINE_S = 2400  # 40 min; 3 cycles ~ 15-18 min expected


def _load_state():
    if STATE.is_file():
        try:
            return json.loads(STATE.read_text())
        except Exception:
            pass
    return {"windows": {}}


def _save_state(st):
    STATE.write_text(json.dumps(st, indent=1))


def plan_count(wid, since_iso=""):
    n = 0
    if not PLANS.is_file():
        return 0
    for line in PLANS.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
        except Exception:
            continue
        if isinstance(rec, dict) and rec.get("window_id") == wid:
            # Count only plans created after THIS window started: stale
            # plans from previous lanes' interrupted runs must not
            # satisfy the 3-plan gate (trial-5 t5w1 defect: 33s window).
            if since_iso and rec.get("ts", "") < since_iso:
                continue
            n += 1
    return n


def queue_snapshot_ids():
    sys.path.insert(0, str(CDIR))
    import queue as qmod  # compute's queue.py, not stdlib
    return sorted({str(r.get("task_id", "")) for r in qmod._load()
                   if isinstance(r, dict) and r.get("task_id")})


def run_window(wid, st):
    print(f"[{time.strftime('%H:%M:%S')}] window {wid}: start", flush=True)
    if STOPFILE.exists():
        STOPFILE.unlink()
        print("  stale STOPFILE removed", flush=True)
    snap = queue_snapshot_ids()
    started_iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    st["windows"][wid] = {"started_at": time.time(),
                          "started_iso": started_iso,
                          "pre_snapshot_n": len(snap),
                          "pre_snapshot_ids": snap}
    _save_state(st)
    logf = CDIR / f"shadow5-{wid}.log"
    env = dict(os.environ, PIPELINE_MODE="shadow",
               PIPELINE_SYNTHETIC_DISPATCH="1",
               PIPELINE_WINDOW_ID=wid)
    with open(logf, "w", encoding="utf-8") as lf:
        proc = subprocess.Popen([sys.executable, "burn.py"], cwd=str(CDIR),
                                env=env, stdout=lf, stderr=subprocess.STDOUT)
    print(f"  engine pid={proc.pid} log={logf} (synthetic mode)", flush=True)
    deadline = time.time() + WINDOW_DEADLINE_S
    stopped = False
    since_iso = started_iso
    try:
        while time.time() < deadline:
            n = plan_count(wid, since_iso)
            if n >= 3:
                print(f"  3 plans seen, creating STOPFILE", flush=True)
                STOPFILE.touch()
                stopped = True
                break
            if proc.poll() is not None:
                print(f"  ENGINE EXITED EARLY rc={proc.returncode} "
                      f"with {n} plans", flush=True)
                break
            time.sleep(POLL_S)
    finally:
        pass
    # wait for clean exit after STOPFILE (engine drains supervisor loop)
    if stopped:
        try:
            rc = proc.wait(timeout=300)
        except Exception:
            rc = "TIMEOUT"
        print(f"  engine exited rc={rc}", flush=True)
        st["windows"][wid]["rc"] = rc
        st["windows"][wid]["stopped_at"] = time.time()
        st["windows"][wid]["plans"] = plan_count(wid, since_iso)
        _save_state(st)
    else:
        st["windows"][wid]["rc"] = proc.poll()
        _save_state(st)


def main():
    st = _load_state()
    for wid in WINDOWS:
        w = st["windows"].get(wid, {})
        if w.get("plans", 0) >= 3 and w.get("rc") == 0:
            print(f"window {wid}: already complete, skipping", flush=True)
            continue
        run_window(wid, st)
    print("trial 5 driver done", flush=True)


if __name__ == "__main__":
    main()
