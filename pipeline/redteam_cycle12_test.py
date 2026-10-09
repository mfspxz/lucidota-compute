"""Red-team cycle 12: run-dir symlink farms, adversarial quota-log
replay, hostile retry args, partitioner hostiles.

0 provider calls. Tmp files only.
"""
from __future__ import annotations

import hashlib
import json
import os
import socket
import threading
from pathlib import Path

import pytest

import allocate
import retry
import workorder as wo_mod
from driver import (
    _open_run_dir,
    _write_run_files,
    RunDirError,
)

SHA = hashlib.sha256(b"wo").hexdigest()


def _hang_guarded(fn, timeout=15):
    """Run fn in a thread: a hang becomes a hard failure, not a stuck
    suite (regression guard for C12-001)."""
    outcome = {}
    t = threading.Thread(target=lambda: outcome.setdefault(
        "r", fn()), daemon=True)
    t.start()
    t.join(timeout)
    assert not t.is_alive(), "HANG: call did not return"
    if isinstance(outcome.get("r"), BaseException):
        raise outcome["r"]
    return outcome.get("r")


# ------------------------------------------------------------------
# J. Run-dir symlink farms (C12-001)
# ------------------------------------------------------------------

def test_12a_rundir_itself_symlink(tmp_path, monkeypatch):
    """A run dir that IS a symlink is refused outright."""
    monkeypatch.chdir(tmp_path)
    real = tmp_path / "real"
    real.mkdir()
    (tmp_path / "link").symlink_to(real)
    with pytest.raises(RunDirError, match="symlink"):
        _open_run_dir("link", "rid", SHA)


def test_12a_planted_symlink_child(tmp_path, monkeypatch):
    """Symlinks planted inside an existing run dir are refused --
    both stray names and a symlinked run-receipt.json."""
    monkeypatch.chdir(tmp_path)
    d = tmp_path / "r"
    d.mkdir()
    (d / "evil").symlink_to("/etc/passwd")
    with pytest.raises(RunDirError, match="planted symlink"):
        _open_run_dir("r", "rid", SHA)
    (d / "evil").unlink()
    (d / "run-receipt.json").symlink_to(tmp_path / "elsewhere")
    with pytest.raises(RunDirError, match="planted symlink"):
        _open_run_dir("r", "rid", SHA)


def test_12a_fifo_run_receipt_no_hang(tmp_path, monkeypatch):
    """C12-001: a FIFO planted as run-receipt.json must be refused
    fast -- the old code blocked forever in read_text()."""
    monkeypatch.chdir(tmp_path)
    d = tmp_path / "r"
    d.mkdir()
    os.mkfifo(d / "run-receipt.json")

    def _try():
        with pytest.raises(RunDirError, match="non-regular"):
            _open_run_dir("r", "rid", SHA)

    _hang_guarded(_try)


def test_12a_socket_run_receipt(tmp_path, monkeypatch):
    """A unix socket as run-receipt.json is refused as non-regular."""
    monkeypatch.chdir(tmp_path)
    d = tmp_path / "r"
    d.mkdir()
    s = socket.socket(socket.AF_UNIX)
    try:
        s.bind(str(d / "run-receipt.json"))
        with pytest.raises(RunDirError, match="non-regular"):
            _open_run_dir("r", "rid", SHA)
    finally:
        s.close()


def test_12a_write_time_plant(tmp_path, monkeypatch):
    """Defense in depth: a symlink planted AFTER _open_run_dir
    validated is still refused at write time."""
    monkeypatch.chdir(tmp_path)
    rd = _open_run_dir("r", "rid", SHA)
    (rd / "run-receipt.json").symlink_to(tmp_path / "elsewhere")
    with pytest.raises(RunDirError, match="non-regular"):
        _write_run_files(rd, {"a": 1}, {"b": 2})


def test_12a_dotdot_and_foreign(tmp_path, monkeypatch):
    """.. escape refused; foreign receipt refused; same-sha re-run
    allowed."""
    monkeypatch.chdir(tmp_path)
    with pytest.raises(RunDirError, match="inside the current"):
        _open_run_dir("../escape", "rid", SHA)
    d = tmp_path / "r"
    d.mkdir()
    (d / "run-receipt.json").write_text(
        json.dumps({"work_order_sha256": "other"}), encoding="utf-8")
    with pytest.raises(RunDirError, match="foreign"):
        _open_run_dir("r", "rid", SHA)
    (d / "run-receipt.json").write_text(
        json.dumps({"work_order_sha256": SHA}), encoding="utf-8")
    assert _open_run_dir("r", "rid", SHA).name == "r"


# ------------------------------------------------------------------
# K. Adversarial quota-log replay
# ------------------------------------------------------------------

def _reserved(pool_id, rid, units):
    return {"event": "reserved", "reservation_id": rid,
            "pool_id": pool_id, "task_id": "t", "attempt_id": "a",
            "units": units, "state": "reserved", "idempotency_key": "",
            "expires_ts": "2099-01-01T00:00:00Z"}


def test_12b_replay_adversarial(tmp_path):
    """Torn tail, corrupt JSON, unknown events/pools, negative units,
    wrong types: replay never crashes, anomalies name every skip,
    good records apply exactly."""
    coord0 = allocate.QuotaCoordinator()
    pid = next(iter(coord0.pools))
    log = tmp_path / "q.jsonl"
    lines = [
        json.dumps(_reserved(pid, "r-good", 2)),
        json.dumps({"event": "refused", "reason_code": "X"}),
        "not json at all",
        json.dumps({"event": "bogus-event"}),
        json.dumps(_reserved("no-such-pool", "r-badpool", 5)),
        json.dumps(_reserved(pid, "r-neg", -3)),
        json.dumps(_reserved(pid, "r-str", "two")),
        json.dumps(_reserved(pid, "r-good2", 1)),
    ]
    # Torn tail: last line cut mid-record.
    tail = json.dumps(_reserved(pid, "r-torn", 9))[:40]
    log.write_text("\n".join(lines) + "\n" + tail, encoding="utf-8")
    replayed = allocate.QuotaCoordinator.replay_log(log)
    assert replayed.replay_anomalies, "skips must be recorded, not silent"
    joined = " ".join(replayed.replay_anomalies)
    for needle in ("torn/corrupt", "unknown event", "unknown pool",
                   "malformed reserved"):
        assert needle in joined, (needle, replayed.replay_anomalies)
    assert replayed.pools[pid]["held"] == 3  # r-good + r-good2 only
    assert replayed.pools[pid]["consumed"] == 0


# ------------------------------------------------------------------
# L. Hostile retry args
# ------------------------------------------------------------------

def test_12c_retry_hostile_args():
    """Huge attempts resolve to the exhausted action (no hang, no
    bigint blowup); everything else is a plain ValueError."""
    cls = next(c for c in retry.FAILURE_CLASSES
               if retry._CLASS_POLICY[c]["retryable"])
    exhausted = retry._CLASS_POLICY[cls]["exhausted"]
    assert retry.next_action(cls, 10**18, 3) == exhausted
    assert retry.backoff_for(cls, 10**18, 3) == 0
    for bad in [lambda: retry.next_action(cls, -1, 3),
                lambda: retry.next_action(cls, 0, 3),
                lambda: retry.next_action(cls, True, 3),
                lambda: retry.next_action(cls, 1, 0),
                lambda: retry.next_action(cls, 1, 4),
                lambda: retry.next_action("nope", 1, 3),
                lambda: retry.next_action(None, 1, 3),
                lambda: retry.backoff_for(cls, -5, 3)]:
        with pytest.raises(ValueError):
            bad()


# ------------------------------------------------------------------
# M. Partitioner hostiles
# ------------------------------------------------------------------

def _wo_goals(goals_text):
    return ("Objective: O.\n\nDevelopment rules:\n- R.\n\n" + goals_text)


def test_12d_partition_hostiles():
    """Duplicate goal numbers, self-dependencies, and a 1MB goal are
    plain parse errors (or clean parses) -- never a hang or crash."""
    dup = _wo_goals("Goal 1 [x]: A.\nDone-When: d\n\n"
                    "Goal 1 [x]: B.\nDone-When: d\n")
    _, errors = wo_mod.parse_workorder(dup)
    assert errors, "duplicate goal numbers must error"
    selfdep = _wo_goals("Goal 1 [x]: A.\nDepends-On: 1\nDone-When: d\n")
    _, errors = wo_mod.parse_workorder(selfdep)
    assert errors, "self-dependency must error"
    big = _wo_goals("Goal 1 [x]: %s\nDone-When: d\n" % ("z" * 1_000_000))
    order, errors = _hang_guarded(
        lambda: wo_mod.parse_workorder(big), timeout=30)
    assert order is not None or errors  # parsed or cleanly rejected
