"""Red-team cycle 7B: run-dir isolation under concurrent runs.

C7B-001 [MED] FIXED: make_run_id used a second-granularity stamp, so two
runs of the same work order starting in the same second got the same
run_id -> the same run dir -> silent last-writer-wins clobber of
run-receipt.json/report.json (the foreign-receipt check passes: same
work_order_sha256). Now microseconds + pid.

0 provider calls (dry-run only).
"""

import json
import multiprocessing as mp
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, ".")
import driver  # noqa: E402


SAMPLE_WO = """Objective: Sample isolation order.

Development rules:
- Production code only.

Goal 1 [inspect]: Inspect the sample widget.
Done-When: inventory recorded

Goal 2 [test]: Test the sample widget.
Done-When: tests pass
"""


def test_7b_runid_unique_inproc():
    ids = {driver.make_run_id("ab" * 32) for _ in range(200)}
    assert len(ids) == 200


def _unshadow_stdlib_queue():
    """Child-process fix: ~/workspace/compute/queue.py shadows the stdlib
    `queue` module that multiprocessing.queues needs. The driver stack
    never imports the compute queue module (only burn.py does), so strip
    the compute dir and pre-import the real stdlib queue."""
    comp = os.path.abspath(str(Path(__file__).resolve().parent.parent))
    sys.path[:] = [p for p in sys.path
                   if os.path.abspath(p or ".") != comp]
    import queue  # noqa: F401  -- stdlib, now unshadowed


def _mkids(n, outdir, k):
    _unshadow_stdlib_queue()
    sys.path.insert(0, ".")
    import driver as _d
    Path(outdir, f"kids-{k}.json").write_text(
        json.dumps([_d.make_run_id("cd" * 32) for _ in range(n)]))


def test_7b_runid_unique_multiproc(tmp_path):
    kids = tmp_path / "kids"
    kids.mkdir()
    procs = [mp.Process(target=_mkids, args=(25, str(kids), k))
             for k in range(4)]
    for pr in procs:
        pr.start()
    for pr in procs:
        pr.join(60)
    assert all(pr.exitcode == 0 for pr in procs)
    ids = []
    for f in sorted(kids.iterdir()):
        ids.extend(json.loads(f.read_text()))
    assert len(ids) == 100
    assert len(set(ids)) == 100


def _dryrun(cwd, wo_path, outdir, k):
    os.chdir(cwd)
    _unshadow_stdlib_queue()
    sys.path.insert(0, ".")
    import driver as _d
    rc = _d.main([wo_path, "--dry-run"])
    Path(outdir, f"rc-{k}.txt").write_text(str(rc))


def test_7b_concurrent_runs_no_clobber(tmp_path):
    """Two concurrent dry-runs of the same work order: distinct run dirs,
    both receipts verify, distinct run_ids."""
    wo = tmp_path / "wo.txt"
    wo.write_text(SAMPLE_WO, encoding="utf-8")
    rcdir = tmp_path / "rc"
    rcdir.mkdir()
    procs = [mp.Process(target=_dryrun,
                        args=(str(tmp_path), str(wo), str(rcdir), k))
             for k in range(2)]
    for pr in procs:
        pr.start()
    for pr in procs:
        pr.join(120)
    assert all(pr.exitcode == 0 for pr in procs)
    rcs = sorted((rcdir).iterdir())
    assert len(rcs) == 2
    assert [f.read_text() for f in rcs] == ["0", "0"]
    dirs = sorted(d for d in (tmp_path / "runs").iterdir() if d.is_dir())
    assert len(dirs) == 2, f"expected 2 run dirs, got {[d.name for d in dirs]}"
    rids = set()
    for d in dirs:
        rcpt = json.loads((d / "run-receipt.json").read_text())
        assert driver.verify_run_receipt({
            "schema": driver.RUN_RECEIPT_SCHEMA,
            "attempts": rcpt.get("attempts", []),
            "seal": rcpt.get("seal", ""),
        }) == []
        rids.add(rcpt["run_id"])
    assert len(rids) == 2


def test_7b_run_id_shape_kept():
    # CHANGE-DETECTION: pins run- prefix/suffix shape; update freely on behavior change; never cite as proof
    rid = driver.make_run_id("ab" * 32)
    assert rid.startswith("run-") and rid.endswith("abababab")
