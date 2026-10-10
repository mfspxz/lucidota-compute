"""Red-team cycle 5A vs ~/workspace/compute/pipeline/.

Target: run-dir handling in driver.py -- ``--run-dir`` with ``..``
traversal, absolute paths, symlinks in the resolution chain, a
pre-existing run dir holding hostile content (planted symlinks,
foreign receipt), a read-only dir, and a run dir colliding with a
regular file. (driver.py has no worktree/tree-edit logic -- grep
confirms -- so there is no tree-edit path to attack here.)

Containment rule under test (driver._open_run_dir): the run dir is
honored EXACTLY AS SPELLED. A relative path escaping the cwd via
``..`` is a plain error (pass an absolute path instead); any symlink
in the resolution chain is a plain error (never followed out or in);
only a receipt from the SAME work order may be overwritten.

0 provider calls: --dry-run / --shadow only (hermetic).
Naming: t5a_ = behavior lock (verified deterministic, must keep
holding). rt5a_ = attack.
"""

import hashlib
import json
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))

import driver
from driver import RunDirError, _open_run_dir, main

WO_1GOAL = """Objective: Probe the run-dir surface.

Development rules:
- Keep it simple.

Goal 1 [implement]: Probe the run-dir surface.
Done-When: probe completes
"""


def _wo(tmp_path, name="wo.txt"):
    p = tmp_path / name
    p.write_text(WO_1GOAL)
    return p


def _wo_sha(wo_path):
    return hashlib.sha256(wo_path.read_bytes()).hexdigest()


def _assert_plain_error(rc, err):
    assert rc == 1
    assert err.startswith("error: --run-dir")
    assert "Traceback" not in err


# ---------------------------------------------------------------------------
# A. traversal / absolute paths
# ---------------------------------------------------------------------------

def test_rt5a_traversal_rejected(tmp_path, capsys, monkeypatch):
    """Attack: --run-dir with .. escaping the cwd -> plain exit-1
    error; nothing is created outside."""
    monkeypatch.chdir(tmp_path)
    wo = _wo(tmp_path)
    for spec in ["../rt5a_escape", "runs/../../rt5a_escape2",
                 "a/../../../rt5a_escape3"]:
        rc = main([str(wo), "--dry-run", "--run-dir", spec])
        _assert_plain_error(rc, capsys.readouterr().err)
    assert not (tmp_path.parent / "rt5a_escape").exists()
    assert not (tmp_path.parent / "rt5a_escape2").exists()
    assert not (tmp_path.parent / "rt5a_escape3").exists()
    assert not (tmp_path / "runs").exists()


def test_rt5a_dotdot_spelled_exactly(tmp_path, monkeypatch):
    """t_: .. that stays inside the cwd is honored verbatim -- the
    normalized location is created, and no phantom intermediate dir
    appears elsewhere."""
    monkeypatch.chdir(tmp_path)
    wo = _wo(tmp_path)
    rc = main([str(wo), "--dry-run", "--run-dir", "nested/../spelled"])
    assert rc == 0
    assert (tmp_path / "spelled" / "run-receipt.json").is_file()
    assert not (tmp_path / "nested").exists()


def test_rt5a_abs_outside_rejected(tmp_path, capsys, monkeypatch):
    """Attack: absolute --run-dir outside the cwd -> plain exit-1
    error; nothing is written outside the invocation directory."""
    work = tmp_path / "work"
    work.mkdir()
    monkeypatch.chdir(work)
    outside = tmp_path / "sibling"
    outside.mkdir()
    wo = _wo(tmp_path)
    rc = main([str(wo), "--dry-run", "--run-dir", str(outside)])
    _assert_plain_error(rc, capsys.readouterr().err)
    assert list(outside.iterdir()) == []


def test_rt5a_abs_uncreatable_plain_err(tmp_path, capsys):
    """Attack: absolute --run-dir that cannot be created (/proc) ->
    plain exit-1 error, never a traceback."""
    wo = _wo(tmp_path)
    target = f"/proc/rt5a-nope-{os.getpid()}"
    rc = main([str(wo), "--dry-run", "--run-dir", target])
    _assert_plain_error(rc, capsys.readouterr().err)


def test_rt5a_abs_inside_ok(tmp_path, monkeypatch):
    """t_: an explicit absolute --run-dir is used verbatim (existing
    suite behavior lock -- driver_test.py relies on this)."""
    monkeypatch.chdir(tmp_path)
    wo = _wo(tmp_path)
    rd = tmp_path / "abs-runs"
    rc = main([str(wo), "--dry-run", "--run-dir", str(rd)])
    assert rc == 0
    assert (rd / "run-receipt.json").is_file()


# ---------------------------------------------------------------------------
# B. symlinks: chain, arg, and planted inside
# ---------------------------------------------------------------------------

def test_rt5a_chain_symlink_rejected(tmp_path, capsys, monkeypatch):
    """Attack: default runs/<run_id> reached through a symlinked
    `runs` dir -> plain error; the symlink target is never written
    through."""
    monkeypatch.chdir(tmp_path)
    outside = tmp_path / "outside"
    outside.mkdir()
    (tmp_path / "runs").symlink_to(outside, target_is_directory=True)
    wo = _wo(tmp_path)
    rc = main([str(wo), "--dry-run"])
    _assert_plain_error(rc, capsys.readouterr().err)
    assert not (outside / "run-receipt.json").exists()
    assert list(outside.iterdir()) == []


def test_rt5a_arg_symlink_rejected(tmp_path, capsys, monkeypatch):
    """Attack: --run-dir itself a symlink pointing outside -> plain
    error, target untouched."""
    monkeypatch.chdir(tmp_path)
    outside = tmp_path / "outside2"
    outside.mkdir()
    link = tmp_path / "linkdir"
    link.symlink_to(outside, target_is_directory=True)
    wo = _wo(tmp_path)
    rc = main([str(wo), "--dry-run", "--run-dir", str(link)])
    _assert_plain_error(rc, capsys.readouterr().err)
    assert list(outside.iterdir()) == []


def test_rt5a_planted_link_refused(tmp_path, capsys, monkeypatch):
    """Attack: existing run dir with report.json planted as a symlink
    to a victim file outside -> plain error; the victim is never
    written through."""
    monkeypatch.chdir(tmp_path)
    rd = tmp_path / "rd"
    rd.mkdir()
    victim = tmp_path / "victim.txt"
    victim.write_text("SENTINEL")
    (rd / "report.json").symlink_to(victim)
    wo = _wo(tmp_path)
    rc = main([str(wo), "--dry-run", "--run-dir", str(rd)])
    _assert_plain_error(rc, capsys.readouterr().err)
    assert victim.read_text() == "SENTINEL"


def test_rt5a_nested_link_component_refused(tmp_path, capsys, monkeypatch):
    """Attack: --run-dir a/b where `a` is a symlink out -> plain
    error even though the spelled path looks nested and innocent."""
    monkeypatch.chdir(tmp_path)
    outside = tmp_path / "outside3"
    outside.mkdir()
    (tmp_path / "a").symlink_to(outside, target_is_directory=True)
    wo = _wo(tmp_path)
    rc = main([str(wo), "--dry-run", "--run-dir", "a/b"])
    _assert_plain_error(rc, capsys.readouterr().err)
    assert list(outside.iterdir()) == []


# ---------------------------------------------------------------------------
# C. collision / clobber semantics
# ---------------------------------------------------------------------------

def test_rt5a_foreign_receipt_refused(tmp_path, capsys, monkeypatch):
    """Attack: run dir holding another run's receipt -> plain error;
    the foreign receipt is never clobbered."""
    monkeypatch.chdir(tmp_path)
    rd = tmp_path / "rd2"
    rd.mkdir()
    foreign = {"schema": "lucidota-sched/1#run-receipt",
               "run_id": "run-foreign",
               "work_order_sha256": "0" * 64}
    (rd / "run-receipt.json").write_text(json.dumps(foreign))
    wo = _wo(tmp_path)
    rc = main([str(wo), "--dry-run", "--run-dir", str(rd)])
    _assert_plain_error(rc, capsys.readouterr().err)
    assert json.loads((rd / "run-receipt.json").read_text()) == foreign


def test_rt5a_garbage_receipt_refused(tmp_path, capsys, monkeypatch):
    """Attack: run-receipt.json with unparseable content -> treated
    as foreign, plain error, never overwritten."""
    monkeypatch.chdir(tmp_path)
    rd = tmp_path / "rd3"
    rd.mkdir()
    (rd / "run-receipt.json").write_text("not json {{{")
    wo = _wo(tmp_path)
    rc = main([str(wo), "--dry-run", "--run-dir", str(rd)])
    _assert_plain_error(rc, capsys.readouterr().err)
    assert (rd / "run-receipt.json").read_text() == "not json {{{"


def test_rt5a_rerun_same_wo_ok(tmp_path, monkeypatch):
    """t_: re-running the SAME work order into the same --run-dir is
    REFUSED once a sealed receipt exists (HIGH J-011 2026-10-10: a
    second run silently overwrote a finished run's record and the
    forgery verified clean). History is immutable by default;
    --force-run-dir rewrites it explicitly."""
    monkeypatch.chdir(tmp_path)
    wo = _wo(tmp_path)
    rd = tmp_path / "rd4"
    assert main([str(wo), "--dry-run", "--run-dir", str(rd)]) == 0
    first = json.loads((rd / "run-receipt.json").read_text())
    assert first["seal"]["chain_head"]
    # Second run, same work order, same dir: refused.
    assert main([str(wo), "--dry-run", "--run-dir", str(rd)]) == 1
    # Explicit --force-run-dir: allowed, receipt refreshed.
    assert main([str(wo), "--dry-run", "--run-dir", str(rd),
                 "--force-run-dir"]) == 0
    second = json.loads((rd / "run-receipt.json").read_text())
    assert second["work_order_sha256"] == _wo_sha(wo) == \
        first["work_order_sha256"]
    assert second["run_id"] != first["run_id"]


def test_rt5a_rundir_is_file(tmp_path, capsys, monkeypatch):
    """Attack: --run-dir collides with a regular file -> plain
    exit-1 error, never a raw FileExistsError traceback."""
    monkeypatch.chdir(tmp_path)
    f = tmp_path / "notadir"
    f.write_text("x")
    wo = _wo(tmp_path)
    rc = main([str(wo), "--dry-run", "--run-dir", str(f)])
    assert rc == 1
    err = capsys.readouterr().err
    assert err.startswith("error: --run-dir")
    assert "not a directory" in err
    assert "Traceback" not in err


def test_rt5a_readonly_plain_error(tmp_path, capsys, monkeypatch):
    """Attack/fail-closed: read-only run dir -> plain exit-1 error
    up front, not a mid-run traceback."""
    if os.geteuid() == 0:
        pytest.skip("root bypasses permission bits")
    monkeypatch.chdir(tmp_path)
    rd = tmp_path / "ro"
    rd.mkdir()
    os.chmod(rd, 0o555)
    try:
        wo = _wo(tmp_path)
        rc = main([str(wo), "--dry-run", "--run-dir", str(rd)])
        assert rc == 1
        err = capsys.readouterr().err
        assert err.startswith("error: --run-dir")
        assert "not writable" in err
        assert "Traceback" not in err
    finally:
        os.chmod(rd, 0o755)


# ---------------------------------------------------------------------------
# D. run_exec path + _open_run_dir unit edges
# ---------------------------------------------------------------------------

def test_rt5a_shadow_symlink_rejected(tmp_path, capsys, monkeypatch):
    """Attack on the run_exec path (--shadow): symlinked run dir ->
    plain error before any dispatch/quota side effects."""
    monkeypatch.chdir(tmp_path)
    outside = tmp_path / "outside4"
    outside.mkdir()
    rd = tmp_path / "rdrun"
    rd.symlink_to(outside, target_is_directory=True)
    wo = _wo(tmp_path)
    rc = main([str(wo), "--shadow", "--run-dir", str(rd)])
    _assert_plain_error(rc, capsys.readouterr().err)
    assert list(outside.iterdir()) == []


def test_t5a_open_rundir_nested_create(tmp_path, monkeypatch):
    """t_: _open_run_dir creates nested dirs inside the cwd and
    returns the resolved path."""
    monkeypatch.chdir(tmp_path)
    wo = _wo(tmp_path)
    sha = _wo_sha(wo)
    rd = _open_run_dir("x/y", "run-id", sha)
    assert rd == tmp_path / "x" / "y"
    assert rd.is_dir()


def test_t5a_open_rundir_none_uses_default(tmp_path, monkeypatch):
    """t_: run_dir=None falls back to runs/<run_id> under the cwd."""
    monkeypatch.chdir(tmp_path)
    wo = _wo(tmp_path)
    sha = _wo_sha(wo)
    rd = _open_run_dir(None, "run-test123", sha)
    assert rd == tmp_path / "runs" / "run-test123"
    assert rd.is_dir()


def test_t5a_open_rundir_rejects_link(tmp_path, monkeypatch):
    """t_: _open_run_dir unit-level: symlink chain -> RunDirError,
    and the message names the redirection."""
    monkeypatch.chdir(tmp_path)
    outside = tmp_path / "o5"
    outside.mkdir()
    link = tmp_path / "l5"
    link.symlink_to(outside, target_is_directory=True)
    with pytest.raises(RunDirError) as e:
        _open_run_dir(str(link), "run-id", "sha")
    assert "symlink" in str(e.value)
