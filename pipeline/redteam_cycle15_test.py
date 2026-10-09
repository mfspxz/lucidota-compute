"""Red-team cycle 15: _append_with_tail under load, shadow plan tampering
between write and compare, quota-log replay with clock jumps.

Module instances via `from pipeline import ...` (R13 lesson).

0 provider calls. Tmp files only.
"""
from __future__ import annotations

import json
import multiprocessing as mp
import os
import threading
from datetime import datetime, timezone
from pathlib import Path

import pytest

from pipeline import allocate
from pipeline import shadow
from pipeline.shadow import ShadowError


def _sealed(tag, prev):
    rec = {"tag": tag, "prev_hash": prev}
    rec["seal"] = shadow._sha(shadow._canon(rec))
    return rec


def _read_recs(path):
    return [json.loads(line) for line in
            Path(path).read_text(encoding="utf-8").splitlines()
            if line.strip()]


def _chain_ok(recs):
    assert recs, "no records appended"
    seals = [r["seal"] for r in recs]
    assert len(set(seals)) == len(seals), "seal fork: duplicate seals"
    prev = "GENESIS"
    for r in recs:
        assert r["prev_hash"] == prev, "chain fork: prev_hash mismatch"
        prev = r["seal"]


# ---------------------------------------------------------------------------
# A. _append_with_tail under load (C15-002 context)
# ---------------------------------------------------------------------------

def test_15a_append_threads(tmp_path):
    """32 threads x 25 appends: every record lands exactly once, seals
    unique, prev_hash chain unforked."""
    p = tmp_path / "plans.jsonl"
    def _work(base):
        for i in range(25):
            shadow._append_with_tail(
                p, "seal", lambda prev, t=f"t{base}-{i}": _sealed(t, prev))
    threads = [threading.Thread(target=_work, args=(b,)) for b in range(32)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(60)
    assert all(not t.is_alive() for t in threads)
    recs = _read_recs(p)
    assert len(recs) == 800
    _chain_ok(recs)


def _mp_worker(path, base, count):
    from pipeline import shadow as _sh
    for i in range(count):
        _sh._append_with_tail(
            Path(path), "seal",
            lambda prev, t=f"w{base}-{i}": {
                **{"tag": t, "prev_hash": prev},
                "seal": _sh._sha(_sh._canon({"tag": t,
                                             "prev_hash": prev}))})


def test_15b_append_procs(tmp_path):
    """4 processes x 20 appends: the advisory flock serializes writers
    across processes -- no fork, no lost record."""
    p = tmp_path / "plans.jsonl"
    procs = [mp.get_context("fork").Process(
        target=_mp_worker, args=(str(p), b, 20)) for b in range(4)]
    for pr in procs:
        pr.start()
    for pr in procs:
        pr.join(120)
    assert all(pr.exitcode == 0 for pr in procs)
    recs = _read_recs(p)
    assert len(recs) == 80
    _chain_ok(recs)


def test_15c_append_build_raises(tmp_path):
    """A raising build callback propagates, releases the lock, and leaves
    no partial line: the next append still chains correctly."""
    p = tmp_path / "plans.jsonl"
    shadow._append_with_tail(p, "seal", lambda prev: _sealed("ok1", prev))
    def _boom(prev):
        raise RuntimeError("boom")
    with pytest.raises(RuntimeError, match="boom"):
        shadow._append_with_tail(p, "seal", _boom)
    shadow._append_with_tail(p, "seal", lambda prev: _sealed("ok2", prev))
    recs = _read_recs(p)
    assert [r["tag"] for r in recs] == ["ok1", "ok2"]
    _chain_ok(recs)


def test_15d_append_symlink_refused(tmp_path):
    """C15-002: a symlinked plans path is refused, never followed."""
    real = tmp_path / "real.jsonl"
    link = tmp_path / "plans.jsonl"
    link.symlink_to(real)
    with pytest.raises(ShadowError, match="non-regular"):
        shadow._append_with_tail(
            link, "seal", lambda prev: _sealed("x", prev))
    with pytest.raises(ShadowError, match="non-regular"):
        shadow._append_many_with_tail(
            link, "seal", [lambda prev: _sealed("x", prev)])
    assert not real.exists()


def test_15e_append_fifo_refused(tmp_path):
    """C15-002: a FIFO at the plans path is refused fast, never opened."""
    fifo = tmp_path / "plans.jsonl"
    os.mkfifo(fifo)
    box = {}
    t = threading.Thread(
        target=lambda: box.setdefault("r", _try_fifo(fifo)), daemon=True)
    t.start()
    t.join(15)
    assert not t.is_alive(), "HANG opening FIFO plans path"
    assert isinstance(box["r"], ShadowError)


def _try_fifo(fifo):
    try:
        shadow._append_with_tail(
            fifo, "seal", lambda prev: _sealed("x", prev))
    except ShadowError as exc:
        return exc
    return None


# ---------------------------------------------------------------------------
# B. Plan tampering between write and compare (C15-001)
# ---------------------------------------------------------------------------

def _write_plans(path, n=3):
    for i in range(n):
        plan = {"plan_id": f"p{i}", "allocations": [{"task_id": f"t{i}"}]}
        shadow._append_with_tail(
            path, "seal",
            lambda prev, pl=plan: {**pl, "prev_hash": prev,
                                   "seal": shadow._sha(shadow._canon(
                                       {**pl, "prev_hash": prev}))})


def _rewrite(path, recs):
    Path(path).write_text(
        "".join(shadow._canon(r) + "\n" for r in recs), encoding="utf-8")


def test_15f_plan_tamper_detected(tmp_path):
    """Flipping a plan's allocation between write and load is detected:
    seal mismatch, compare never runs on it."""
    p = tmp_path / "plans.jsonl"
    _write_plans(p)
    recs = _read_recs(p)
    assert shadow.verify_plan_chain(recs) == []
    recs[1]["allocations"][0]["task_id"] = "tX-evil"
    _rewrite(p, recs)
    assert shadow.verify_plan_chain(_read_recs(p)) != []
    with pytest.raises(ShadowError, match="seal mismatch"):
        shadow.load_verified_plans(p)


def test_15g_plan_prev_tamper(tmp_path):
    """Rewriting a prev_hash breaks the chain and is detected."""
    p = tmp_path / "plans.jsonl"
    _write_plans(p)
    recs = _read_recs(p)
    # Re-seal plan 1 onto a forged prev so its own seal is valid but the
    # link is broken.
    recs[1]["prev_hash"] = "forged"
    recs[1]["seal"] = shadow._sha(shadow._canon(
        {k: v for k, v in recs[1].items() if k != "seal"}))
    _rewrite(p, recs)
    with pytest.raises(ShadowError, match="chain break"):
        shadow.load_verified_plans(p)


def test_15h_plan_valid_loads(tmp_path):
    """An untampered chain loads cleanly."""
    p = tmp_path / "plans.jsonl"
    _write_plans(p, n=5)
    loaded = shadow.load_verified_plans(p)
    assert [r["plan_id"] for r in loaded] == [f"p{i}" for i in range(5)]


def test_15i_plan_torn_line(tmp_path):
    """A torn/corrupt line in the plans file fails the load closed."""
    p = tmp_path / "plans.jsonl"
    _write_plans(p, n=2)
    with open(p, "a", encoding="utf-8") as fh:
        fh.write('{"plan_id": "torn",\n')
    with pytest.raises(ShadowError, match="torn/corrupt"):
        shadow.load_verified_plans(p)


# ---------------------------------------------------------------------------
# C. Quota-log replay with clock jumps (C15-003)
# ---------------------------------------------------------------------------

def _qlog(path, expires="2030-01-01T00:00:00+00:00"):
    pid = list(allocate.seed_pools()["pools"].keys())[0]
    rec = {"event": "reserved", "reservation_id": "r1", "pool_id": pid,
           "units": 3, "state": "reserved", "expires_ts": expires,
           "idempotency_key": "k1"}
    Path(path).write_text(json.dumps(rec) + "\n", encoding="utf-8")
    return pid


def test_15j_clock_naive_ok(tmp_path):
    """A naive now_fn is treated as UTC (consistent with _iso): replay
    works and TTL is accounted."""
    p = str(tmp_path / "q.jsonl")
    pid = _qlog(p)
    coord = allocate.QuotaCoordinator.replay_log(
        p, now_fn=lambda: datetime(2026, 1, 1))  # naive
    assert coord.pools[pid]["held"] == 3  # expires 2030: still held
    assert coord.replay_anomalies == []


def test_15k_clock_garbage_rejected(tmp_path):
    """C15-003: a now_fn returning str/int/None is a plain AllocatorError
    at the seam -- never a raw TypeError in TTL comparisons."""
    p = str(tmp_path / "q.jsonl")
    _qlog(p)
    for bad in ("2026-01-01", 12345, None):
        with pytest.raises(allocate.AllocatorError, match="now_fn"):
            allocate.QuotaCoordinator.replay_log(
                p, now_fn=lambda b=bad: b)


def test_15l_clock_jump_expiry(tmp_path):
    """TTL accounting across a clock jump: replaying the same log with a
    later now expires the hold; replay is a pure function of (log, now)."""
    p = str(tmp_path / "q.jsonl")
    pid = _qlog(p, expires="2026-06-01T00:00:00+00:00")
    early = allocate.QuotaCoordinator.replay_log(
        p, now_fn=lambda: datetime(2026, 1, 1, tzinfo=timezone.utc))
    late = allocate.QuotaCoordinator.replay_log(
        p, now_fn=lambda: datetime(2026, 7, 1, tzinfo=timezone.utc))
    assert early.pools[pid]["held"] == 3
    assert late.pools[pid]["held"] == 0
    again = allocate.QuotaCoordinator.replay_log(
        p, now_fn=lambda: datetime(2026, 1, 1, tzinfo=timezone.utc))
    assert again.pools[pid]["held"] == 3
