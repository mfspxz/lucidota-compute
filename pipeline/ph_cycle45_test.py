"""PH cycle 45: atomic stale-claim takeover (wave19 HIGH) + claim-file
type discipline (wave19 MEDIUM).

The wave19 re-attack showed the cycle-40 takeover was check-then-act:
two drivers racing one stale claim both passed adjudication before
either wrote (49/120 double-wins). The critical section is now
serialized with an flock(LOCK_EX) on a per-dir lock file; the atomic
rename + post-write re-verification remain as defense in depth.

Separately, the claim file is now type-checked (regular file only,
lstat -- never following a redirection) and read through a bounded,
non-blocking, O_NOFOLLOW reader: a planted FIFO fails closed instead of
hanging the driver forever, a planted symlink is refused instead of
being followed by the takeover write.
"""

import json
import os
import sys
import tempfile
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))

from driver import (  # noqa: E402
    _claim_run_dir,
    _claim_is_regular,
    _read_claim_bounded,
    _takeover_claim,
    _release_run_claim,
    _pid_alive,
    RunDirError,
)


def _tmpdir():
    d = Path(tempfile.mkdtemp(prefix="ph45-"))
    return d


def _plant_stale(d: Path):
    (d / ".run-claim.json").write_text(json.dumps({
        "run_id": "run-dead", "pid": 2 ** 30,
        "claimed_at": "2026-10-10T00:00:00+00:00",
        "work_order_sha256": "x"}) + "\n")


def _read(d: Path):
    return json.loads((d / ".run-claim.json").read_text())


# -- takeover semantics ----------------------------------------------------

def test_stale_takeover_wins_and_owns_bytes():
    """PROPERTY: stale takeover wins and owns the bytes"""
    d = _tmpdir()
    _plant_stale(d)
    _claim_run_dir(d, "run-taker", "wosha", False)
    now = _read(d)
    assert now["run_id"] == "run-taker"
    assert now["pid"] == os.getpid()


def test_live_claim_refuses():
    """PROPERTY: live claim refused"""
    d = _tmpdir()
    (d / ".run-claim.json").write_text(json.dumps({
        "run_id": "run-live", "pid": 1,
        "claimed_at": "x", "work_order_sha256": "y"}) + "\n")
    with pytest.raises(RunDirError):
        _claim_run_dir(d, "run-honest", "wosha", False)


def test_force_takes_over_live_claim():
    """PROPERTY: force takes a live claim"""
    d = _tmpdir()
    (d / ".run-claim.json").write_text(json.dumps({
        "run_id": "run-live", "pid": 1,
        "claimed_at": "x", "work_order_sha256": "y"}) + "\n")
    _claim_run_dir(d, "run-forcer", "wosha", True)
    assert _read(d)["run_id"] == "run-forcer"


def test_reentrant_same_run_ok():
    """PROPERTY: reentrant same-run claim never deadlocks"""
    d = _tmpdir()
    _claim_run_dir(d, "run-same", "wosha", False)
    _claim_run_dir(d, "run-same", "wosha", False)  # must not deadlock


def test_fresh_claim_no_lockfile_issues():
    """PROPERTY: fresh claim; lock file is a regular file"""
    d = _tmpdir()
    _claim_run_dir(d, "run-fresh", "wosha", False)
    assert _read(d)["run_id"] == "run-fresh"
    # Lock file exists and is a regular file (scan-safe).
    lock = d / ".run-claim.lock"
    assert lock.is_file() and not lock.is_symlink()


def test_lost_takeover_race_refuses(monkeypatch):
    """PROPERTY: lost race refuses; post-write re-verification

Post-write re-verification fires: if the bytes in the file after
    our rename are not ours, we refuse instead of proceeding."""
    d = _tmpdir()
    _plant_stale(d)
    import driver as drv
    real_rename = os.rename

    def evil_rename(src, dst):
        real_rename(src, dst)
        # Another "winner" clobbers immediately after our atomic rename.
        Path(dst).write_text(json.dumps({
            "run_id": "run-evil-winner", "pid": 999999999,
            "claimed_at": "x", "work_order_sha256": "y"}) + "\n")

    monkeypatch.setattr(os, "rename", evil_rename)
    with pytest.raises(RunDirError):
        drv._takeover_claim(d / ".run-claim.json",
                            '{"run_id": "run-me"}\n', "run-me", d)


def test_release_only_own_pid():
    """PROPERTY: release only own pid"""
    d = _tmpdir()
    _claim_run_dir(d, "run-mine", "wosha", False)
    _release_run_claim(d)
    assert not (d / ".run-claim.json").exists()
    # Foreign claim: release leaves it alone.
    (d / ".run-claim.json").write_text(json.dumps({
        "run_id": "run-other", "pid": 2 ** 30,
        "claimed_at": "x", "work_order_sha256": "y"}) + "\n")
    _release_run_claim(d)
    assert (d / ".run-claim.json").exists()


# -- type discipline -------------------------------------------------------

def test_fifo_claim_refuses_cleanly():
    """PROPERTY: FIFO refused fail-closed"""
    d = _tmpdir()
    os.mkfifo(str(d / ".run-claim.json"))
    with pytest.raises(RunDirError):
        _claim_run_dir(d, "run-x", "wosha", False)


def test_symlink_claim_refuses_cleanly():
    """PROPERTY: symlink refused, never followed"""
    d = _tmpdir()
    victim = d / "victim.txt"
    victim.write_text("ORIGINAL\n")
    (d / ".run-claim.json").symlink_to(victim)
    with pytest.raises(RunDirError):
        _claim_run_dir(d, "run-x", "wosha", False)
    assert victim.read_text() == "ORIGINAL\n"


def test_dir_claim_refuses_cleanly():
    """PROPERTY: directory refused"""
    d = _tmpdir()
    (d / ".run-claim.json").mkdir()
    with pytest.raises(RunDirError):
        _claim_run_dir(d, "run-x", "wosha", False)


def test_bounded_read_never_blocks_on_fifo():
    """PROPERTY: never hangs on a FIFO"""
    d = _tmpdir()
    os.mkfifo(str(d / ".run-claim.json"))
    # Would hang forever pre-fix (blocking read_text on a FIFO with no
    # writer). O_NONBLOCK + regular-file check -> None, immediately.
    assert _read_claim_bounded(d / ".run-claim.json") is None


def test_bounded_read_rejects_symlink():
    """PROPERTY: symlink rejected"""
    d = _tmpdir()
    target = d / "target.json"
    target.write_text(json.dumps({"run_id": "r"}) + "\n")
    (d / ".run-claim.json").symlink_to(target)
    assert _read_claim_bounded(d / ".run-claim.json") is None


def test_bounded_read_parses_regular_claim():
    """CHANGE-DETECTION: pins regular-claim parse"""
    d = _tmpdir()
    _plant_stale(d)
    got = _read_claim_bounded(d / ".run-claim.json")
    assert got["run_id"] == "run-dead"


def test_claim_is_regular():
    """CHANGE-DETECTION: pins predicate truth table"""
    d = _tmpdir()
    assert _claim_is_regular(d / ".nope") is False
    _plant_stale(d)
    assert _claim_is_regular(d / ".run-claim.json") is True
    os.mkfifo(str(d / "f"))
    assert _claim_is_regular(d / "f") is False
    (d / "s").symlink_to(d / ".run-claim.json")
    assert _claim_is_regular(d / "s") is False


def test_pid_alive_basics():
    """CHANGE-DETECTION: pins pid_alive truth table"""
    assert _pid_alive(os.getpid()) is True
    assert _pid_alive(2 ** 30) is False
    assert _pid_alive(None) is False
    assert _pid_alive("bogus") is False
    assert _pid_alive(-1) is False
