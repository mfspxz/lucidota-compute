"""Lane-A tests for pipeline.driver (Goals 1+2: CLI + dry-run).

Run: cd ~/workspace/compute/pipeline && python3 -m pytest driver_laneA_test.py -q
0 provider calls. Full driver suite (>=25 tests) is lane B's scope.
"""

import hashlib
import sys

import pytest

sys.path.insert(0, ".")
import driver


SAMPLE_WO = """Objective: Sample driver test order.

Development rules:
- Production code only.

Goal 1 [inspect]: Inspect the sample widget.
Done-When: inventory recorded

Goal 2 [implement]: Implement the sample widget.
Group: sample
Done-When: widget implemented

Goal 3 [test]: Test the sample widget.
Group: sample
Depends-On: 2
Done-When: tests pass
"""

REAL_WO = "/home/hatch/workspace/batch-compile/driver.work-order.txt"


def _write(tmp_path, text, name="wo.txt"):
    p = tmp_path / name
    p.write_text(text, encoding="utf-8")
    return str(p)


def _run(capsys, argv):
    with pytest.raises(SystemExit) as exc:
        driver.main(argv)
    return exc.value.code, capsys.readouterr()


# -- Goal 1: CLI skeleton ---------------------------------------------

def test_help_exits_0_shows_flags(capsys):
    """CHANGE-DETECTION: pins help flag list"""
    code, out = _run(capsys, ["--help"])
    assert code == 0
    for flag in ("--dry-run", "--shadow", "--live", "--provider",
                 "--run-dir", "--timeout-secs", "--max-attempts"):
        assert flag in out.out, flag


def test_no_mode_exits_2(capsys):
    """CHANGE-DETECTION: pins exit code"""
    code, out = _run(capsys, [REAL_WO])
    assert code == 2


def test_two_modes_exits_2(capsys):
    """CHANGE-DETECTION: pins exit code"""
    code, out = _run(capsys, ["--dry-run", "--live", REAL_WO])
    assert code == 2


def test_bad_timeout_exits_2(capsys):
    """CHANGE-DETECTION: pins exit code"""
    code, out = _run(capsys, ["--dry-run", "--timeout-secs", "0", REAL_WO])
    assert code == 2


def test_missing_file_exits_1(capsys):
    """CHANGE-DETECTION: pins exit code and message"""
    assert driver.main(["--dry-run", "/no/such/wo.txt"]) == 1
    out = capsys.readouterr()
    assert "not found" in out.err


def test_main_entrypoint_exists():
    """CHANGE-DETECTION: pins exit-code constants"""
    assert callable(driver.main)
    assert driver.EXIT_OK == 0
    assert driver.EXIT_RUN_FAILED == 1
    assert driver.EXIT_USAGE == 2


# -- Goal 2: dry-run path ---------------------------------------------

def test_malformed_wo_exits_1(tmp_path, capsys):
    """CHANGE-DETECTION: pins malformed exit"""
    bad = _write(tmp_path, "this is not a work order\n")
    assert driver.main(["--dry-run", bad]) == 1
    out = capsys.readouterr()
    assert "malformed" in out.err.lower()


def test_dryrun_sample_exits_0(tmp_path, capsys):
    """CHANGE-DETECTION: pins dry-run output lines"""
    wo = _write(tmp_path, SAMPLE_WO)
    assert driver.main(["--dry-run", wo]) == 0
    out, _ = capsys.readouterr()
    assert "run_id: run-" in out
    assert "work_order_sha256: " in out
    assert "scheduled order" in out


def test_dryrun_tier_counts(tmp_path):
    """CHANGE-DETECTION: pins sample work-order partition counts"""
    wo = _write(tmp_path, SAMPLE_WO)
    raw = open(wo, "rb").read()
    plan = driver.plan_dry_run(raw.decode(), hashlib.sha256(raw).hexdigest(),
                               "run-test", provider=None)
    assert plan["ok"] is True
    assert plan["n_goals"] == 3
    assert plan["t3_units"] == 1   # goal 1 standalone
    assert plan["t2_bundles"] == 1  # goals 2+3 grouped
    assert plan["t1_kit"] == 1
    assert plan["refusals"] == []


def test_dryrun_prints_wo_sha(tmp_path, capsys):
    """CHANGE-DETECTION: pins sha printing"""
    wo = _write(tmp_path, SAMPLE_WO)
    raw = open(wo, "rb").read()
    expect = hashlib.sha256(raw).hexdigest()
    assert driver.main(["--dry-run", wo]) == 0
    out, _ = capsys.readouterr()
    assert expect in out


def test_dryrun_plan_deterministic(tmp_path):
    """PROPERTY: dry-run plan deterministic"""
    wo = _write(tmp_path, SAMPLE_WO)
    raw = open(wo, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    p1 = driver.plan_dry_run(raw.decode(), sha, "run-a")
    p2 = driver.plan_dry_run(raw.decode(), sha, "run-b")
    k1 = [(a["task_id"], a["tier"]) for a in p1["allocations"]]
    k2 = [(a["task_id"], a["tier"]) for a in p2["allocations"]]
    assert k1 == k2 and len(k1) == 3


def test_dryrun_reservations_synthetic(tmp_path):
    """PROPERTY: dry-run never spends; synthetic reservations only"""
    wo = _write(tmp_path, SAMPLE_WO)
    raw = open(wo, "rb").read()
    plan = driver.plan_dry_run(raw.decode(), hashlib.sha256(raw).hexdigest(),
                               "run-test")
    # No-spend coordinator: synthetic ids only, one request per allocation.
    assert all(a["reservation_id"].startswith("dry-rsv-")
               for a in plan["allocations"])
    assert len(plan["dry_quota_requests"]) == len(plan["allocations"])


def test_provider_override_applies(tmp_path, capsys):
    """CHANGE-DETECTION: pins provider override output"""
    wo = _write(tmp_path, SAMPLE_WO)
    assert driver.main(["--dry-run", "--provider", "acme", wo]) == 0
    out, _ = capsys.readouterr()
    assert "provider=acme" in out


def test_runnable_t0_is_subset(tmp_path):
    """PROPERTY: runnable is a subset of allocated; T3 dispatchable at t=0"""
    wo = _write(tmp_path, SAMPLE_WO)
    raw = open(wo, "rb").read()
    plan = driver.plan_dry_run(raw.decode(), hashlib.sha256(raw).hexdigest(),
                               "run-test")
    all_ids = {a["task_id"] for a in plan["allocations"]}
    run_ids = {a["task_id"] for a in plan["runnable_at_t0"]}
    assert run_ids <= all_ids
    t3_ids = {a["task_id"] for a in plan["allocations"] if a["tier"] == 3}
    assert t3_ids <= run_ids  # T3 always dispatchable at t=0


def test_dryrun_real_workorder_exits_0(capsys):
    """CHANGE-DETECTION: pins real work-order shape"""
    assert driver.main(["--dry-run", REAL_WO]) == 0
    out, _ = capsys.readouterr()
    assert "tier 3 units: 1" in out
    assert "tier 1 kit: 1" in out


# -- not-implemented modes (lane B extends these) ----------------------

def test_shadow_stub_exits_1(tmp_path, capsys, monkeypatch):
    # Goal 6 (integration lane) superseded the lane-A stub: --shadow now
    # runs the full fake-adapter dispatch loop and exits 0.
    """CHANGE-DETECTION: pins shadow loop behavior"""
    monkeypatch.chdir(tmp_path)
    rc = driver.main(["--shadow", REAL_WO, "--run-dir",
                      str(tmp_path / "runs")])
    assert rc == 0
    out = capsys.readouterr()
    assert "per-tier:" in out.out


def test_live_stub_exits_1(capsys):
    # Goal 6: --live with no injected adapter is a plain error, exit 1.
    """CHANGE-DETECTION: pins live no-adapter error"""
    assert driver.main(["--live", REAL_WO]) == 1
    out = capsys.readouterr()
    assert "adapter" in out.err
