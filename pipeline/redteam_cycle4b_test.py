"""Red-team cycle 4B vs ~/workspace/compute/pipeline/allocate.py.

Crash-recovery paths of QuotaCoordinator under hostile conditions:
SIGKILL/os._exit in the narrowest reserve windows (subprocess probes),
torn log tails, corrupt middle lines, malformed events, in-flight holds
across restart, TTL boundaries, double replay, and log file
replacement/deletion. Fake providers / virtual time only. 0 real calls.

t_ = behavior lock (verified deterministic). rt4b_ = attack; a failing
rt4b_ before a fix = confirmed defect.

Confirmed defects fixed this cycle:
  D4B-001 [HIGH]   replay_log crashed (JSONDecodeError/KeyError) on a torn
                   or corrupt log line -- kill mid-append made recovery
                   impossible. Now: skip-and-count, recorded.
  D4B-002 [MEDIUM] replay_log re-held time-expired reservations (held
                   overstated until a sweep ran). Now: TTL accounted at
                   replay, dead holds rebuild as "expired".
  D4B-003 [LOW]    missing log / unknown-pool reservations were silently
                   swallowed by replay. Now: surfaced in replay_anomalies.
"""

import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

UTC = timezone.utc
COMPUTE_DIR = str(Path(__file__).resolve().parent.parent)


class Clock:
    def __init__(self):
        self.t = datetime(2026, 1, 1, tzinfo=UTC)

    def now(self):
        return self.t

    def advance(self, seconds):
        self.t = self.t + timedelta(seconds=seconds)


def _pool_id():
    from pipeline.allocate import seed_pools
    return next(iter(seed_pools()["pools"]))


def _coord(tmp_path, clock=None, name="r.jsonl"):
    from pipeline.allocate import QuotaCoordinator
    return QuotaCoordinator(log_path=str(tmp_path / name),
                            now_fn=clock.now if clock else None)


def _replay(path, clock=None):
    from pipeline.allocate import QuotaCoordinator
    return QuotaCoordinator.replay_log(str(path),
                                       now_fn=clock.now if clock else None)


def _wlog(path, chunks):
    """Write raw chunks (str) to the log path, byte-exact."""
    with open(path, "w", encoding="utf-8") as fh:
        for c in chunks:
            fh.write(c)


def _reserved_line(rid, pid, units, task="t", key="", clock=None):
    from pipeline.allocate import _iso
    now = clock.now() if clock else datetime.now(UTC)
    exp = now + timedelta(seconds=120)
    rec = {"event": "reserved", "schema": "lucidota-sched/1#quota-reservation",
           "reservation_id": rid, "pool_id": pid, "task_id": task,
           "attempt_id": "a", "units": units, "state": "reserved",
           "idempotency_key": key, "expires_ts": _iso(exp)}
    return json.dumps(rec, sort_keys=True, separators=(",", ":")) + "\n"


# ---------------------------------------------------------------------------
# Attack 1: SIGKILL / os._exit in the narrowest reserve windows (subprocess)
# ---------------------------------------------------------------------------

_PROBE_TMPL = """import os, sys
sys.path.insert(0, {compute!r})
from pipeline.allocate import QuotaCoordinator
log = sys.argv[1]
c = QuotaCoordinator(log_path=log)
pid = next(iter(c.pools))
{hook}
c.reserve(pid, {{"task_id": {task!r}, "attempt_id": "a",
                "units": {units}, "minter": "x"}})
os._exit(99)  # must never be reached
"""


def _run_probe(tmp_path, hook, task, units):
    probe = tmp_path / "probe.py"
    probe.write_text(_PROBE_TMPL.format(compute=COMPUTE_DIR, hook=hook,
                                        task=task, units=units))
    log = str(tmp_path / "k.jsonl")
    proc = subprocess.run([sys.executable, str(probe), log],
                          capture_output=True, timeout=30)
    return proc, log


def test_kill_before_log_no_leak(tmp_path):
    # Kill between the last in-memory mutation (held += units) and the
    # first durable byte: _append_log never runs. Replay must restore
    # EXACTLY the pre-kill state -- no leaked held, no phantom record.
    proc, log = _run_probe(tmp_path,
                           "c._append_log = lambda rec: os._exit(0)",
                           "t-kill1", 3)
    assert proc.returncode == 0, proc.stderr.decode()
    c2 = _replay(log)
    pid = _pool_id()
    assert c2.reservations == {}
    assert c2.snapshot()[pid]["held"] == 0


def test_kill_after_log_no_loss(tmp_path):
    # Kill after the durable log append but before reserve() returns to
    # the caller: the reservation IS durable and must be replayed whole.
    proc, log = _run_probe(
        tmp_path,
        "orig = c._append_log\n"
        "def _killer(rec):\n"
        "    orig(rec)\n"
        "    os._exit(0)\n"
        "c._append_log = _killer",
        "t-kill2", 3)
    assert proc.returncode == 0, proc.stderr.decode()
    c2 = _replay(log)
    pid = _pool_id()
    assert c2.snapshot()[pid]["held"] == 3
    live = [r for r in c2.reservations.values() if r["task_id"] == "t-kill2"]
    assert len(live) == 1 and live[0]["state"] == "reserved"


def test_kill_mid_fsync_consistent(tmp_path):
    # Kill between write() and fsync(): the line may be torn or complete.
    # Either way replay must not crash and must never half-apply.
    proc, log = _run_probe(tmp_path,
                           "os.fsync = lambda fd: os._exit(0)",
                           "t-kill3", 2)
    assert proc.returncode == 0, proc.stderr.decode()
    c2 = _replay(log)  # must not raise
    pid = _pool_id()
    live = [r for r in c2.reservations.values() if r["task_id"] == "t-kill3"]
    if live:
        assert live[0]["state"] == "reserved"
        assert c2.snapshot()[pid]["held"] == 2
    else:
        assert c2.snapshot()[pid]["held"] == 0


# ---------------------------------------------------------------------------
# Attack 2: torn last log line
# ---------------------------------------------------------------------------

def test_torn_tail_dropped(tmp_path):
    pid = _pool_id()
    clock = Clock()
    good = _reserved_line("rsv-good", pid, 4, clock=clock)
    torn = '{"event":"reserved","reservation_id":"rsv-torn","pool_id":'  # no \n
    log = tmp_path / "t.jsonl"
    _wlog(log, [good, torn])
    c2 = _replay(log, clock)  # must not raise
    assert "rsv-torn" not in c2.reservations  # half-entry never resurrected
    assert c2.reservations["rsv-good"]["state"] == "reserved"
    assert c2.snapshot()[pid]["held"] == 4  # no leaked, no phantom
    assert len(c2.replay_anomalies) == 1 and "line 2" in c2.replay_anomalies[0]


def test_torn_released_failclosed(tmp_path):
    # A torn "released" line is dropped: the hold STAYS (fail-closed
    # direction -- capacity remains held, never double-spent).
    pid = _pool_id()
    clock = Clock()
    good = _reserved_line("rsv-hold", pid, 2, clock=clock)
    torn = '{"event":"released","reservation_id":"rsv-ho'  # no \n
    log = tmp_path / "t.jsonl"
    _wlog(log, [good, torn])
    c2 = _replay(log, clock)
    assert c2.reservations["rsv-hold"]["state"] == "reserved"
    assert c2.snapshot()[pid]["held"] == 2
    assert len(c2.replay_anomalies) == 1


def test_full_line_no_newline_applied(tmp_path):
    # A COMPLETE record without a trailing newline is not torn: applied.
    pid = _pool_id()
    clock = Clock()
    line = _reserved_line("rsv-nonl", pid, 1, clock=clock).rstrip("\n")
    log = tmp_path / "t.jsonl"
    _wlog(log, [line])
    c2 = _replay(log, clock)
    assert c2.reservations["rsv-nonl"]["state"] == "reserved"
    assert c2.snapshot()[pid]["held"] == 1
    assert c2.replay_anomalies == []


# ---------------------------------------------------------------------------
# Attack 3: in-flight holds across restart + TTL boundaries
# ---------------------------------------------------------------------------

def test_inflight_reheld_after_restart(tmp_path):
    clock = Clock()
    c = _coord(tmp_path, clock)
    pid = _pool_id()
    c.reserve(pid, {"task_id": "t1", "attempt_id": "a1", "units": 3,
                    "minter": "x"})
    c.reserve(pid, {"task_id": "t2", "attempt_id": "a2", "units": 2,
                    "minter": "x"})
    del c  # crash: no release, no reconcile, no sweep
    c2 = _replay(tmp_path / "r.jsonl", clock)
    assert c2.snapshot()[pid]["held"] == 5  # re-held, not leaked, not lost
    assert all(r["state"] == "reserved" for r in c2.reservations.values())
    assert c2.replay_anomalies == []


def test_replay_expires_dead_holds(tmp_path):
    # D4B-002: replay must not re-hold reservations whose TTL already
    # elapsed -- they rebuild as "expired", freeing the capacity.
    clock = Clock()
    c = _coord(tmp_path, clock)
    pid = _pool_id()
    r = c.reserve(pid, {"task_id": "t1", "attempt_id": "a1", "units": 3,
                        "minter": "x"})
    rid = r["reservation_id"]
    later = Clock()
    later.advance(121)  # past the 120s TTL
    c2 = _replay(tmp_path / "r.jsonl", later)
    assert c2.reservations[rid]["state"] == "expired"
    assert c2.snapshot()[pid]["held"] == 0


def _reserve_at(tmp_path, name, clock):
    c = _coord(tmp_path, clock, name=name)
    pid = _pool_id()
    r = c.reserve(pid, {"task_id": "t", "attempt_id": "a", "units": 1,
                        "minter": "x"})
    return c, pid, r["reservation_id"]


def test_sweep_ttl_minus1_holds(tmp_path):
    clock = Clock()
    c, pid, rid = _reserve_at(tmp_path, "a.jsonl", clock)
    clock.advance(119)
    assert c.sweep_expired() == []
    assert c.reservations[rid]["state"] == "reserved"


def test_sweep_ttl_exact_boundary(tmp_path):
    # exp <= now: at EXACTLY the TTL the reservation is expired.
    clock = Clock()
    c, pid, rid = _reserve_at(tmp_path, "b.jsonl", clock)
    clock.advance(120)
    assert c.sweep_expired() == [rid]
    assert c.reservations[rid]["state"] == "expired"
    assert c.snapshot()[pid]["held"] == 0


def test_sweep_ttl_plus1_expires(tmp_path):
    clock = Clock()
    c, pid, rid = _reserve_at(tmp_path, "c.jsonl", clock)
    clock.advance(121)
    assert c.sweep_expired() == [rid]


# ---------------------------------------------------------------------------
# Attack 4: double replay
# ---------------------------------------------------------------------------

def test_double_replay_noop(tmp_path):
    clock = Clock()
    c = _coord(tmp_path, clock)
    pid = _pool_id()
    r1 = c.reserve(pid, {"task_id": "t1", "attempt_id": "a1", "units": 3,
                         "minter": "x"})
    r2 = c.reserve(pid, {"task_id": "t2", "attempt_id": "a2", "units": 2,
                         "minter": "x"})
    c.release(r1["reservation_id"])
    c.reconcile(r2["reservation_id"], 2)
    log = tmp_path / "r.jsonl"
    before = log.read_bytes()
    c2 = _replay(log, clock)
    c3 = _replay(log, clock)  # second replay: must change nothing
    assert c2.snapshot() == c3.snapshot()
    assert c2.reservations == c3.reservations
    assert c2.replay_anomalies == c3.replay_anomalies == []
    assert log.read_bytes() == before  # replay is read-only


# ---------------------------------------------------------------------------
# Attack 5: log file replaced / deleted mid-run
# ---------------------------------------------------------------------------

def test_log_deleted_flagged_fresh(tmp_path):
    clock = Clock()
    c = _coord(tmp_path, clock)
    pid = _pool_id()
    c.reserve(pid, {"task_id": "t", "attempt_id": "a", "units": 3,
                    "minter": "x"})
    os.unlink(tmp_path / "r.jsonl")
    c2 = _replay(tmp_path / "r.jsonl", clock)  # must not raise
    assert c2.snapshot()[pid]["held"] == 0  # fresh-start accounting
    assert any("missing" in a for a in c2.replay_anomalies)  # never silent


def test_log_swapped_unknown_pool(tmp_path):
    # A swapped-in log referencing foreign pools: reservations dropped,
    # but the drop is RECORDED, never silent (D4B-003).
    pid = _pool_id()
    clock = Clock()
    ghost = _reserved_line("rsv-ghost", "pool-ghost", 9, clock=clock)
    real = _reserved_line("rsv-real", pid, 2, clock=clock)
    log = tmp_path / "r.jsonl"
    _wlog(log, [ghost, real])
    c2 = _replay(log, clock)
    assert "rsv-ghost" not in c2.reservations
    assert c2.snapshot()[pid]["held"] == 2
    assert any("pool-ghost" in a for a in c2.replay_anomalies)


def test_log_is_dir_raises(tmp_path):
    d = tmp_path / "d.jsonl"
    d.mkdir()
    with pytest.raises(OSError):  # fail-closed and loud, never silent
        _replay(d)


# ---------------------------------------------------------------------------
# Attack 6: corrupt middle line + malformed events
# ---------------------------------------------------------------------------

def test_corrupt_middle_line_skipped(tmp_path):
    pid = _pool_id()
    clock = Clock()
    log = tmp_path / "r.jsonl"
    _wlog(log, [_reserved_line("rsv-a", pid, 2, clock=clock),
                "{this is not json\n",
                _reserved_line("rsv-b", pid, 5, clock=clock)])
    c2 = _replay(log, clock)
    assert c2.snapshot()[pid]["held"] == 7  # both good lines applied
    assert set(c2.reservations) == {"rsv-a", "rsv-b"}
    assert len(c2.replay_anomalies) == 1
    assert "line 2" in c2.replay_anomalies[0]
    c3 = _replay(log, clock)  # deterministic across replays
    assert c3.snapshot() == c2.snapshot()
    assert c3.replay_anomalies == c2.replay_anomalies


def test_malformed_reserved_skipped(tmp_path):
    pid = _pool_id()
    clock = Clock()
    bad1 = json.dumps({"event": "reserved", "pool_id": pid, "units": 2})
    bad2 = json.dumps({"event": "reserved", "reservation_id": "r2",
                       "pool_id": pid, "units": "3"})
    bad3 = json.dumps({"event": "reserved", "reservation_id": "r3",
                       "pool_id": pid, "units": True})
    log = tmp_path / "r.jsonl"
    _wlog(log, [b + "\n" for b in (bad1, bad2, bad3)]
          + [_reserved_line("rsv-ok", pid, 4, clock=clock)])
    c2 = _replay(log, clock)  # must not raise KeyError/TypeError
    assert c2.snapshot()[pid]["held"] == 4
    assert set(c2.reservations) == {"rsv-ok"}
    assert len(c2.replay_anomalies) == 3


def test_bad_consumed_keeps_hold(tmp_path):
    # A "consumed" event with a corrupt actual_units is dropped whole:
    # the reservation stays reserved and the hold is kept (fail-closed).
    pid = _pool_id()
    clock = Clock()
    log = tmp_path / "r.jsonl"
    _wlog(log, [_reserved_line("rsv-c", pid, 3, clock=clock),
                json.dumps({"event": "consumed", "reservation_id": "rsv-c",
                            "actual_units": "lots"}) + "\n"])
    c2 = _replay(log, clock)
    assert c2.reservations["rsv-c"]["state"] == "reserved"
    assert c2.snapshot()[pid]["held"] == 3
    assert len(c2.replay_anomalies) == 1


def test_unknown_event_noted(tmp_path):
    pid = _pool_id()
    clock = Clock()
    log = tmp_path / "r.jsonl"
    _wlog(log, [_reserved_line("rsv-u", pid, 1, clock=clock),
                json.dumps({"event": "frobnicated", "x": 1}) + "\n"])
    c2 = _replay(log, clock)
    assert c2.snapshot()[pid]["held"] == 1  # accounting unaffected
    assert len(c2.replay_anomalies) == 1
    assert "frobnicated" in c2.replay_anomalies[0]


def test_routine_events_silent(tmp_path):
    # "refused" and "deduped" are routine: ignored with no anomaly noise.
    pid = _pool_id()
    clock = Clock()
    log = tmp_path / "r.jsonl"
    _wlog(log, [json.dumps({"event": "refused", "pool_id": pid,
                            "reason_code": "BUDGET_EXCEEDED"}) + "\n",
                json.dumps({"event": "deduped",
                            "idempotency_key": "k",
                            "reservation_id": "r"}) + "\n",
                _reserved_line("rsv-r", pid, 1, clock=clock)])
    c2 = _replay(log, clock)
    assert c2.snapshot()[pid]["held"] == 1
    assert c2.replay_anomalies == []


def test_clean_log_no_anomalies(tmp_path):
    clock = Clock()
    c = _coord(tmp_path, clock)
    pid = _pool_id()
    r = c.reserve(pid, {"task_id": "t", "attempt_id": "a", "units": 2,
                        "minter": "x"})
    c.release(r["reservation_id"])
    c2 = _replay(tmp_path / "r.jsonl", clock)
    assert c2.replay_anomalies == []
    assert c2.snapshot()[pid] == {"limit": c2.snapshot()[pid]["limit"],
                                  "held": 0, "consumed": 0}
