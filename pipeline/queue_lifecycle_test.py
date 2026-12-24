"""R-WK-05 queue lifecycle tests (UF-016): claim -> execute -> receipt -> verify -> expire.

The compute pipeline's queue is the QuotaCoordinator reservation
lifecycle in allocate.py (03-schemas.md sec 5b states:
reserved | consumed | released | expired, TTL 120s, append-only JSONL
log as the receipt chain, replay_log() as crash-recovery verify).
These tests walk one reservation through the FULL lifecycle in order
and assert every transition, the receipt log events that prove it,
and the replayed state after a simulated crash.

0 provider calls. Simulated clock only.
Run: cd ~/workspace/compute/pipeline && python3 -m pytest queue_lifecycle_test.py -q
"""

import json
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, ".")
import allocate
from allocate import QuotaCoordinator


class Clock:
    def __init__(self):
        self.t = datetime(2026, 1, 1, tzinfo=timezone.utc)

    def now(self):
        return self.t

    def advance(self, seconds):
        self.t = self.t + timedelta(seconds=seconds)


def _coord(tmp_path, clock):
    return QuotaCoordinator(log_path=str(tmp_path / "reservations.jsonl"),
                            now_fn=clock.now)


def _pool(coord):
    return sorted(coord.snapshot().keys())[0]


def _events(tmp_path):
    path = tmp_path / "reservations.jsonl"
    if not path.exists():
        return []
    return [json.loads(line) for line in
            path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _claim(coord, pool, task="wk05-task", units=2):
    r = coord.reserve(pool, {"task_id": task, "attempt_id": "a1",
                             "units": units})
    assert not r.get("refused"), f"claim refused: {r}"
    return r


# -- claim -----------------------------------------------------------------

def test_claim_reserves_and_holds_units(tmp_path):
    clock = Clock()
    c = _coord(tmp_path, clock)
    pool = _pool(c)
    before = c.snapshot()[pool]
    r = _claim(c, pool)
    assert r["state"] == "reserved"
    assert r["reservation_id"].startswith("rsv")
    assert r["expires_ts"]  # TTL stamped at claim time
    after = c.snapshot()[pool]
    assert after["held"] == before["held"] + 2
    assert after["consumed"] == before["consumed"]


def test_claim_is_single_spend_under_idempotency_key(tmp_path):
    clock = Clock()
    c = _coord(tmp_path, clock)
    pool = _pool(c)
    req = {"task_id": "wk05-idem", "attempt_id": "a1", "units": 1,
           "idempotency_key": "wk05-key-1"}
    r1 = c.reserve(pool, req)
    r2 = c.reserve(pool, req)
    assert r1["reservation_id"] == r2["reservation_id"]
    assert c.snapshot()[pool]["held"] == 1


# -- execute ---------------------------------------------------------------

def test_execute_reconciles_reserved_to_consumed(tmp_path):
    clock = Clock()
    c = _coord(tmp_path, clock)
    pool = _pool(c)
    r = _claim(c, pool, units=3)
    done = c.reconcile(r["reservation_id"], 3)
    assert done is not None and done["state"] == "consumed"
    assert done["actual_units"] == 3
    snap = c.snapshot()[pool]
    assert snap["held"] == 0 and snap["consumed"] == 3
    # A consumed reservation cannot be executed twice.
    assert c.reconcile(r["reservation_id"], 3) is None


# -- receipt ---------------------------------------------------------------

def test_receipt_log_records_claim_and_execute_events(tmp_path):
    clock = Clock()
    c = _coord(tmp_path, clock)
    pool = _pool(c)
    r = _claim(c, pool)
    c.reconcile(r["reservation_id"], 2)
    events = _events(tmp_path)
    kinds = [e["event"] for e in events]
    assert kinds == ["reserved", "consumed"], kinds
    assert events[0]["reservation_id"] == r["reservation_id"]
    assert events[1]["reservation_id"] == r["reservation_id"]
    assert events[1]["actual_units"] == 2


# -- verify ----------------------------------------------------------------

def test_verify_replay_rebuilds_state_after_crash(tmp_path):
    clock = Clock()
    c = _coord(tmp_path, clock)
    pool = _pool(c)
    r1 = _claim(c, pool, task="wk05-a", units=2)
    _claim(c, pool, task="wk05-b", units=1)
    c.reconcile(r1["reservation_id"], 2)
    live = c.snapshot()
    rebuilt = QuotaCoordinator.replay_log(
        str(tmp_path / "reservations.jsonl"), now_fn=clock.now)
    assert rebuilt.snapshot() == live
    assert rebuilt.replay_anomalies == []


# -- expire ----------------------------------------------------------------

def test_expire_sweeps_past_ttl_and_frees_hold(tmp_path):
    clock = Clock()
    c = _coord(tmp_path, clock)
    pool = _pool(c)
    r = _claim(c, pool, units=2)
    clock.advance(allocate.RESERVATION_TTL_S + 1)
    expired = c.sweep_expired()
    assert expired == [r["reservation_id"]]
    assert c.reservations[r["reservation_id"]]["state"] == "expired"
    assert c.snapshot()[pool]["held"] == 0
    # Expired is terminal: no execute, no double-sweep.
    assert c.reconcile(r["reservation_id"], 2) is None
    assert c.sweep_expired() == []
    kinds = [e["event"] for e in _events(tmp_path)]
    assert kinds == ["reserved", "expired"], kinds


def test_no_expire_before_ttl(tmp_path):
    clock = Clock()
    c = _coord(tmp_path, clock)
    pool = _pool(c)
    r = _claim(c, pool)
    clock.advance(allocate.RESERVATION_TTL_S - 1)
    assert c.sweep_expired() == []
    assert c.reservations[r["reservation_id"]]["state"] == "reserved"


# -- full lifecycle, in order ----------------------------------------------

def test_full_lifecycle_claim_execute_receipt_verify_expire(tmp_path):
    clock = Clock()
    c = _coord(tmp_path, clock)
    pool = _pool(c)
    # claim two units of work
    done_r = _claim(c, pool, task="wk05-done", units=2)
    stale_r = _claim(c, pool, task="wk05-stale", units=1)
    # execute one to completion
    assert c.reconcile(done_r["reservation_id"], 2)["state"] == "consumed"
    # receipts exist for every transition so far
    kinds = [e["event"] for e in _events(tmp_path)]
    assert kinds == ["reserved", "reserved", "consumed"], kinds
    # verify: replay rebuilds identical accounting
    rebuilt = QuotaCoordinator.replay_log(
        str(tmp_path / "reservations.jsonl"), now_fn=clock.now)
    assert rebuilt.snapshot() == c.snapshot()
    # expire the abandoned claim after the TTL
    clock.advance(allocate.RESERVATION_TTL_S + 1)
    assert c.sweep_expired() == [stale_r["reservation_id"]]
    # final verify: replay still reconciles after expiry
    rebuilt2 = QuotaCoordinator.replay_log(
        str(tmp_path / "reservations.jsonl"), now_fn=clock.now)
    assert rebuilt2.snapshot() == c.snapshot()
    assert rebuilt2.reservations[stale_r["reservation_id"]]["state"] == "expired"
    assert rebuilt2.reservations[done_r["reservation_id"]]["state"] == "consumed"
