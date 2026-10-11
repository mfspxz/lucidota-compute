"""Product-hardening batch 5, cycle 13: kill machinery + allocator fairness.

- HIGH J-001-residual (wave6 re-attack): kill checked at the loop top and
  at dispatch_plan entry, but ~2.1s of setup elapsed between the entry
  check and adapter.execute() with no re-check. Fix: worker.run_unit
  re-checks flags.killed() immediately before adapter.execute() and
  raises KillObserved (dispatch failed closed first).
- MEDIUM J-001-residual (wave7): kill during the honored retry backoff
  waited out the full window (29.02s measured). Fix: backoff sleeps in
  1s increments re-reading the flag (_sleep_kill_aware).
- LOW W7-B: allocator fairness -- per (pool, task_id) reserve rate cap
  (10 per 600s) with a named FAIRNESS_LIMIT refusal; the measured
  1/min release+re-reserve loop can no longer deny a claimant forever.

Zero provider calls: fake adapters only. Synthetic work orders only.
"""

import json
import os
from datetime import datetime, timezone
from pathlib import Path

import pytest

import driver
from driver import _sleep_kill_aware
try:
    # Same module object the driver/worker use (package import wins in
    # both, so the KillObserved class identity matches at runtime).
    from pipeline.driver_dispatch import (
        FakeDispatchClient,
        KillObserved,
        build_envelope,
        dispatch_plan,
    )
except ImportError:
    from driver_dispatch import (
        FakeDispatchClient,
        KillObserved,
        build_envelope,
        dispatch_plan,
    )
from worker import run_unit
from allocate import QuotaCoordinator
from partition import group_related, partition_checklist
from workorder import parse_workorder, validate_parsed


WO_1GOAL = """Objective: Prove the kill machinery.

Development rules:
- Preserve existing work.
- Reuse the existing stack.
- Keep deterministic logic deterministic.
- Do not exceed assigned resource limits.

Goal 1 [implement]: Write the probe unit.
Done-When: probe unit yields one artifact
"""


def _prepare(text, tmp_path):
    pw, errors = parse_workorder(text, created_by="ph4")
    assert pw is not None, f"parse failed: {errors}"
    assert errors == []
    ok, verrs = validate_parsed(pw)
    assert ok, f"validate failed: {verrs}"
    pw_dict = pw.to_dict()
    t3_units = partition_checklist(pw_dict)
    bundles = group_related(pw_dict, t3_units)
    t3_envs = []
    for u in t3_units:
        e = dict(u)
        e["assignment_id"] = u["unit_id"]
        t3_envs.append(e)
    t2_envs = []
    for b in bundles:
        e = dict(b)
        e["assignment_id"] = b["bundle_id"]
        t2_envs.append(e)
    coord = QuotaCoordinator(log_path=tmp_path / "quota.jsonl")
    from allocate import assign_tiered, schedule_order
    allocs = assign_tiered(t3_envs, t2_envs, None, coord.snapshot(),
                           govern_fn=lambda p: {
                               "allowed": True,
                               "governor_receipt_ref": "gov-ph4",
                               "reason_code": None},
                           coordinator=coord)
    return {"allocs": allocs, "coord": coord,
            "sched": schedule_order(allocs, {})}


class _RecordingAdapter:
    """Fake provider adapter that records execute() calls."""

    def __init__(self, text="probe-bytes " * 8):
        self.calls = []
        self.text = text

    def execute(self, envelope):
        self.calls.append(envelope)
        return {"artifact_text": self.text,
                "response": {"summary": "synthetic output; no provider used"},
                "elapsed_seconds": 0.0}


# ---------------------------------------------------------------------------
# J-001 residual: pre-execute re-check in worker.run_unit
# ---------------------------------------------------------------------------

def test_c13_kill_pre_execute_refuses(tmp_path, monkeypatch):
    """PROPERTY: kill set means the adapter never executes; dispatch failed closed

PIPELINE_KILL set: run_unit raises KillObserved BEFORE adapter
    execute() is called, and the open dispatch is failed closed.

    This is the wave6 repro shape (kill landed between the dispatch_plan
    entry check and adapter.execute): the unit must never execute.
    """
    prep = _prepare(WO_1GOAL, tmp_path)
    alloc = prep["sched"][0]
    env = build_envelope(alloc)
    adapter = _RecordingAdapter()
    dc = FakeDispatchClient()
    monkeypatch.setenv("PIPELINE_KILL", "1")
    with pytest.raises(KillObserved):
        run_unit(env, alloc, adapter, artifact_dir=tmp_path / "art",
                 dispatch_client=dc,
                 now_fn=lambda: "2026-10-10T12:00:00Z")
    assert adapter.calls == [], "adapter must never execute under kill"
    assert len(dc.failed) == 1
    assert dc.failed[0]["reason"] == "kill_observed_pre_execute"
    assert dc.completed == []


def test_c13_no_kill_executes_normally(tmp_path, monkeypatch):
    """CHANGE-DETECTION: control pin

Control: without the kill flag the pre-execute check is a no-op."""
    monkeypatch.delenv("PIPELINE_KILL", raising=False)
    prep = _prepare(WO_1GOAL, tmp_path)
    alloc = prep["sched"][0]
    env = build_envelope(alloc)
    adapter = _RecordingAdapter()
    dc = FakeDispatchClient()
    rec = run_unit(env, alloc, adapter, artifact_dir=tmp_path / "art",
                   dispatch_client=dc,
                   now_fn=lambda: "2026-10-10T12:00:00Z")
    assert rec.terminal_state == "completed"
    assert len(adapter.calls) == 1


# ---------------------------------------------------------------------------
# J-001 residual 2: kill-aware backoff sleep
# ---------------------------------------------------------------------------

def test_c13_sleep_kill_aware_full_window(monkeypatch):
    """CHANGE-DETECTION: pins 1s-increment sleep

No kill: the full backoff elapses in 1s increments."""
    monkeypatch.delenv("PIPELINE_KILL", raising=False)
    sleeps: list = []
    assert _sleep_kill_aware(sleeps.append, 3) is True
    assert sleeps == [1.0, 1.0, 1.0], sleeps


def test_c13_sleep_kill_aware_cut_short(monkeypatch):
    """PROPERTY: kill mid-backoff stops the sleep

Kill set mid-backoff: the sleep stops, returning False."""
    monkeypatch.delenv("PIPELINE_KILL", raising=False)
    sleeps: list = []

    def _sleeper(s):
        sleeps.append(s)
        if len(sleeps) == 2:
            monkeypatch.setenv("PIPELINE_KILL", "1")

    assert _sleep_kill_aware(_sleeper, 30) is False
    assert sleeps == [1.0, 1.0], sleeps


def test_c13_kill_in_backoff_aborts(tmp_path, monkeypatch):
    """MIXED: prompt abort with sealed kill event is a property; exact sleep count and exit code are pins

End-to-end (driver run): kill 2s into the 30s RETRYABLE backoff.

    The run must abort promptly (not after 29 more seconds) and seal
    with the kill event. Wave7 measured 29.02s latency for this shape.
    """
    monkeypatch.delenv("PIPELINE_KILL", raising=False)
    monkeypatch.chdir(tmp_path)
    wo = tmp_path / "wo.txt"
    wo.write_text(WO_1GOAL, encoding="utf-8")
    rd = tmp_path / "runs"
    args = driver.parse_args([str(wo), "--live", "--run-dir", str(rd),
                              "--max-attempts", "5"])

    class _AlwaysFail:
        def __init__(self):
            self.n = 0

        def execute(self, envelope):
            self.n += 1
            raise RuntimeError("synthetic retryable failure")

    sleeps: list = []

    def _sleep_fn(s):
        sleeps.append(s)
        if len(sleeps) == 2:
            # Kill lands 2s into the 30s backoff (the wave7 repro shape).
            monkeypatch.setenv("PIPELINE_KILL", "1")

    rc = driver.run_exec(args, "live", wo, wo.read_bytes(),
                         adapter=_AlwaysFail(),
                         dispatch_client=FakeDispatchClient(),
                         sleep_fn=_sleep_fn)
    # An aborted run seals but exits non-zero (existing contract:
    # EXIT_RUN_FAILED when aborted).
    assert rc == 1, "aborted runs seal with a failure exit code"
    assert len(sleeps) == 2, f"backoff cut short, not slept out: {sleeps}"
    receipt = json.loads((rd / "run-receipt.json").read_text(
        encoding="utf-8"))
    assert receipt["aborted"] is True
    assert len(receipt["kill_events"]) >= 1
    assert receipt["kill_events"][0]["units_dispatched_before_kill"] >= 0


# ---------------------------------------------------------------------------
# W7-B: allocator per-claimant fairness
# ---------------------------------------------------------------------------

class _Clock:
    def __init__(self):
        self.t = datetime(2026, 1, 1, tzinfo=timezone.utc)

    def now(self):
        return self.t

    def advance(self, seconds):
        from datetime import timedelta
        self.t = self.t + timedelta(seconds=seconds)


def _coord(tmp_path, clock):
    return QuotaCoordinator(log_path=str(tmp_path / "r.jsonl"),
                            now_fn=clock.now)


def test_c13_fairness_cap_refuses_loop(tmp_path):
    """PROPERTY: 11th reserve in 600s refused; FAIRNESS_LIMIT is vocabulary

The measured attack shape (release+re-reserve loop, same task):
    the 11th reserve inside 600s is refused with FAIRNESS_LIMIT."""
    clock = _Clock()
    c = _coord(tmp_path, clock)
    pid = next(iter(c.pools))
    for i in range(10):
        r = c.reserve(pid, {"task_id": "attacker", "attempt_id": f"a{i}",
                            "units": 1})
        assert "refused" not in r, f"reserve {i} refused early: {r}"
        c.release(r["reservation_id"])
        clock.advance(60)  # 1/min loop, the wave7 attack cadence
    r = c.reserve(pid, {"task_id": "attacker", "attempt_id": "a10",
                        "units": 1})
    assert r.get("refused") is True
    assert r["reason_code"] == "FAIRNESS_LIMIT"


def test_c13_fairness_window_resets(tmp_path):
    """PROPERTY: window expiry resets the cap

After the window passes, the claimant reserves again."""
    clock = _Clock()
    c = _coord(tmp_path, clock)
    pid = next(iter(c.pools))
    for i in range(10):
        r = c.reserve(pid, {"task_id": "t", "attempt_id": f"a{i}",
                            "units": 1})
        c.release(r["reservation_id"])
    r = c.reserve(pid, {"task_id": "t", "attempt_id": "aX", "units": 1})
    assert r.get("refused") is True
    clock.advance(601)
    r = c.reserve(pid, {"task_id": "t", "attempt_id": "aY", "units": 1})
    assert "refused" not in r


def test_c13_fairness_other_claimants_unaffected(tmp_path):
    """PROPERTY: cap is per-claimant

The cap is per (pool, task_id): a legit claimant is not punished
    for the attacker's loop."""
    clock = _Clock()
    c = _coord(tmp_path, clock)
    pid = next(iter(c.pools))
    for i in range(10):
        r = c.reserve(pid, {"task_id": "attacker", "attempt_id": f"a{i}",
                            "units": 1})
        c.release(r["reservation_id"])
    r = c.reserve(pid, {"task_id": "legit", "attempt_id": "a1", "units": 1})
    assert "refused" not in r, r


def test_c13_fairness_legitimate_retries_fit(tmp_path):
    """PROPERTY: bounded retry cadence never trips the cap

The driver's bounded retry loop (max_attempts=3) never trips the
    cap: 3 attempts x several units stay far under 10/window."""
    clock = _Clock()
    c = _coord(tmp_path, clock)
    pid = next(iter(c.pools))
    for unit in range(3):
        for att in range(3):
            r = c.reserve(pid, {"task_id": f"unit-{unit}",
                                "attempt_id": f"a{att}", "units": 1})
            assert "refused" not in r, r
            c.release(r["reservation_id"])
            clock.advance(35)  # ~a backoff apart
