#!/usr/bin/env python3
"""PIPE-010 Trial 4 driver: 3 STOPFILE-bounded shadow burn windows.

Resume-capable: state lives in shadow_trial4_state.json (real disk, not
/tmp). Re-running skips windows that already have >=3 plans in
pipeline-plans.jsonl. Each window: start engine (PIPELINE_MODE=shadow),
wait for 3 shadow plans for the window id, create STOPFILE, wait for
clean exit (rc=0 expected). 0 provider calls made BY THIS DRIVER; the
engine itself runs the legacy pacers (real dispatches, recorded).
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

CDIR = Path("/home/hatch/workspace/compute")
STATE = CDIR / "shadow_trial4_state.json"
STOPFILE = CDIR / "burn.STOP"
PLANS = CDIR / "pipeline-plans.jsonl"
WINDOWS = ["shadow-t4cw1", "shadow-t4cw2", "shadow-t4cw3"]
POLL_S = 15
WINDOW_DEADLINE_S = 2400  # 40 min; 3 cycles ~ 10-13 min expected


def _load_state():
    if STATE.is_file():
        try:
            return json.loads(STATE.read_text())
        except Exception:
            pass
    return {"windows": {}}


def _save_state(st):
    STATE.write_text(json.dumps(st, indent=1))


def plan_count(wid):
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
    st["windows"][wid] = {"started_at": time.time(),
                          "pre_snapshot_n": len(snap),
                          "pre_snapshot_ids": snap}
    _save_state(st)
    logf = CDIR / f"shadow4-{wid}.log"
    env = dict(os.environ, PIPELINE_MODE="shadow",
               PIPELINE_WINDOW_ID=wid)
    with open(logf, "w", encoding="utf-8") as lf:
        proc = subprocess.Popen([sys.executable, "burn.py"], cwd=str(CDIR),
                                env=env, stdout=lf, stderr=subprocess.STDOUT)
    print(f"  engine pid={proc.pid} log={logf}", flush=True)
    deadline = time.time() + WINDOW_DEADLINE_S
    stopped = False
    try:
        while time.time() < deadline:
            n = plan_count(wid)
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
        else:
            print(f"  DEADLINE exceeded with {plan_count(wid)} plans",
                  flush=True)
    finally:
        pass
    try:
        rc = proc.wait(timeout=600)
    except subprocess.TimeoutExpired:
        proc.kill()
        rc = proc.wait()
        print(f"  engine did not stop after STOPFILE; killed", flush=True)
    print(f"  engine exited rc={rc}", flush=True)
    if STOPFILE.exists():
        STOPFILE.unlink()
    st["windows"][wid]["rc"] = rc
    st["windows"][wid]["stopped_via_stopfile"] = stopped
    st["windows"][wid]["ended_at"] = time.time()
    _save_state(st)
    return rc


def main():
    st = _load_state()
    for wid in WINDOWS:
        n = plan_count(wid)
        w = st["windows"].get(wid, {})
        if n >= 3 and w.get("rc") == 0:
            print(f"window {wid}: already complete ({n} plans, rc=0) "
                  f"-- skipping", flush=True)
            continue
        rc = run_window(wid, st)
        if rc != 0:
            print(f"window {wid}: rc={rc} -- HONEST STOP, "
                  f"not proceeding silently", flush=True)
            sys.exit(2)
    print("all windows complete", flush=True)


if __name__ == "__main__":
    main()
