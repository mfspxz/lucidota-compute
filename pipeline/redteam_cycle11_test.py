"""Red-team cycle 11: deepseek pool exhaustion under concurrent live
runs, falsification chain under SIGKILL mid-append, shadow comparator
10k-scale performance, receipt old-schema migration (read-only: the
envelope layer is outside this lane's write scope).

0 provider calls. Tmp files only -- never the real trust files.
"""
from __future__ import annotations

import hashlib
import json
import os
import signal
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

import pytest

import integrity as integ
import allocate
import shadow

COMPUTE_DIR = Path(integ.__file__).resolve().parent


def _deepseek_pool_id(coord):
    for pid, p in coord.pools.items():
        if p.get("profile_id") == "deepseek-direct":
            return pid
    raise AssertionError("no deepseek-direct pool in seeds")


# ------------------------------------------------------------------
# F. DeepSeek pool exhaustion under concurrent live runs
# ------------------------------------------------------------------

def test_11a_deepseek_exhaustion(tmp_path):
    """32 concurrent live-run reservers against the 6-wide deepseek
    pool: exactly 6 reservations, 26 clean BUDGET_EXCEEDED refusals,
    held == 6, no double-spend; reconcile -> consumed == 6, held == 0;
    kill-and-replay rebuilds the exact accounting."""
    log = tmp_path / "quota.jsonl"
    coord = allocate.QuotaCoordinator(log_path=log)
    pool_id = _deepseek_pool_id(coord)
    assert coord.pools[pool_id]["limit"] == 6
    results, guard = [], threading.Lock()

    def _run(i):
        r = coord.reserve(pool_id, {
            "task_id": f"live-{i}", "attempt_id": "a1", "units": 1,
            "minter": "allocator", "idempotency_key": f"live-key-{i}"})
        with guard:
            results.append(r)

    threads = [threading.Thread(target=_run, args=(i,)) for i in range(32)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(30)
    ok = [r for r in results if not r.get("refused")]
    refused = [r for r in results if r.get("refused")]
    assert len(ok) == 6, f"expected 6 reservations, got {len(ok)}"
    assert len(refused) == 26
    assert all(r["reason_code"] == "BUDGET_EXCEEDED" for r in refused)
    assert len({r["reservation_id"] for r in ok}) == 6
    assert coord.pools[pool_id]["held"] == 6
    for r in ok:
        assert coord.reconcile(r["reservation_id"], 1) is not None
    assert coord.pools[pool_id]["held"] == 0
    assert coord.pools[pool_id]["consumed"] == 6
    replayed = allocate.QuotaCoordinator.replay_log(log)
    rp = replayed.pools[pool_id]
    assert (rp["held"], rp["consumed"]) == (0, 6), replayed.replay_anomalies


def test_11a_exhaust_release_recycle(tmp_path):
    """After exhaustion, releasing 2 reservations recycles exactly 2
    units: 2 new reserves succeed, the 3rd is refused again."""
    coord = allocate.QuotaCoordinator(log_path=tmp_path / "q.jsonl")
    pool_id = _deepseek_pool_id(coord)
    made = []
    for i in range(6):
        r = coord.reserve(pool_id, {"task_id": f"t{i}", "units": 1,
                                    "idempotency_key": f"k{i}"})
        assert not r.get("refused")
        made.append(r)
    assert coord.reserve(pool_id, {"task_id": "x", "units": 1})["refused"]
    assert coord.release(made[0]["reservation_id"]) is True
    assert coord.release(made[1]["reservation_id"]) is True
    r1 = coord.reserve(pool_id, {"task_id": "n1", "units": 1,
                                 "idempotency_key": "nk1"})
    r2 = coord.reserve(pool_id, {"task_id": "n2", "units": 1,
                                 "idempotency_key": "nk2"})
    assert not r1.get("refused") and not r2.get("refused")
    assert coord.reserve(pool_id, {"task_id": "n3", "units": 1})["refused"]
    assert coord.pools[pool_id]["held"] == 6


# ------------------------------------------------------------------
# G. Falsification chain under SIGKILL mid-append
# ------------------------------------------------------------------

_CHILD_APPEND_LINES = [
    "import sys",
    "sys.path.insert(0, {COMPUTE})",
    "import integrity as integ",
    "p = {P}",
    "pad = 'y' * 50000",
    "i = 0",
    "open({READY}, 'w').write('go')",
    "while True:",
    "    integ.append_chained(p, {{'tag': 'hot', 'i': i, 'pad': pad}})",
    "    i += 1",
    "",
]


def _child_script(compute, p, ready):
    return "\n".join(
        ln.format(COMPUTE=repr(str(compute)), P=repr(str(p)),
                  READY=repr(str(ready)))
        for ln in _CHILD_APPEND_LINES)


def test_11b_sigkill_mid_append(tmp_path):
    """SIGKILL a hot appender at varied timings: the chain file must
    NEVER verify TRUE with a torn tail. Torn tail -> (False, lineno)
    naming the torn line; clean prefix -> (True, -1). chain_info must
    never raise on the wreckage."""
    for round_ in range(5):
        p = tmp_path / f"f{round_}.jsonl"
        ready = tmp_path / f"ready{round_}"
        for i in range(3):
            integ.append_chained(p, {"tag": "seed", "i": i})
        script = (tmp_path / f"app{round_}.py").write_text(
            _child_script(COMPUTE_DIR, p, ready), encoding="utf-8")
        proc = subprocess.Popen([sys.executable, str(script)])
        for _ in range(100):
            if ready.exists():
                break
            time.sleep(0.05)
        time.sleep(0.15 + 0.1 * round_)  # vary the kill timing
        proc.send_signal(signal.SIGKILL)
        proc.wait(timeout=30)
        raw = p.read_bytes()
        torn = bool(raw) and not raw.endswith(b"\n")
        ok, bad = integ.verify_chain(p)
        info = integ.chain_info(p)  # must not raise
        assert info["records"] >= 3
        if torn:
            n_complete = len([ln for ln in raw.split(b"\n") if ln])
            assert ok is False, "torn tail verified TRUE -- chain broken"
            assert bad == n_complete + 1, (bad, n_complete)
        else:
            assert ok is True, f"clean prefix failed at line {bad}"


# ------------------------------------------------------------------
# H. Shadow comparator 10k-scale performance
# ------------------------------------------------------------------

def _recs10k(n):
    return [{"task_id": f"task-{i:05d}", "objective": f"obj {i}",
             "kind": "compute", "lane": "nvidia"} for i in range(n)]


def _allow(proposal):
    return {"allowed": True, "governor_receipt_ref": "gov-fake-1",
            "reason_code": "ALLOW"}


def test_11c_batch_equivalence(tmp_path):
    """_append_many_with_tail produces byte-identical chains to the old
    per-receipt _append_with_tail loop: same seals, same order, chain
    verifies. The batching is purely an I/O optimization (C11-001)."""
    sys.path.insert(0, str(COMPUTE_DIR))
    import envelope as E

    def _builds():
        bs = []
        for i in range(40):
            payload = {"task_id": "t-%03d" % i, "i": i}

            def _b(prev, _p=payload, _i=i):
                return E.wrap("shadow-test", "rcpt-%04d" % _i,
                              "claimed", _p, prev_hash=prev, ts="t")
            bs.append(_b)
        return bs

    new_path, old_path = tmp_path / "new.jsonl", tmp_path / "old.jsonl"
    sealed_new = shadow._append_many_with_tail(new_path, "seal", _builds())
    sealed_old = [shadow._append_with_tail(old_path, "seal", b)
                  for b in _builds()]
    assert [e["seal"] for e in sealed_new] == [e["seal"] for e in sealed_old]
    # Second batch on the same files must chain onto the first batch's
    # tail (not re-anchor at GENESIS): this caught a real bug where the
    # batch tail-read dropped the read chunks.
    sealed_new2 = shadow._append_many_with_tail(new_path, "seal", _builds())
    sealed_old2 = [shadow._append_with_tail(old_path, "seal", b)
                   for b in _builds()]
    assert ([e["seal"] for e in sealed_new + sealed_new2]
            == [e["seal"] for e in sealed_old + sealed_old2])
    E.verify_chain([dict(e) for e in sealed_new + sealed_new2])
    E.verify_chain([dict(e) for e in sealed_old + sealed_old2])


def test_11c_comparator_10k_perf(tmp_path):
    # MIXED: completes with coverage (PROPERTY); dt<30 perf pin (CHANGE-DETECTION)
    """10k queue records through plan -> compare -> coverage: must
    finish in a sane budget (no O(n^2) blowup) with sane coverage."""
    recs = _recs10k(10_000)
    t0 = time.monotonic()
    plan = shadow.build_shadow_plan(
        queue_records=recs,
        quota_observation={"nvidia_paused": True},
        govern_fn=_allow, cycle=11, window_id="w-10k",
        now_fn=lambda: datetime(2026, 10, 9, 12, tzinfo=timezone.utc),
        plans_path=tmp_path / "plans.jsonl",
        shadow_log_dir=tmp_path / "shq")
    actuals = [{"task_id": r["task_id"], "ts": "2026-10-09T12:00:01Z",
                "provider": "nvidia"} for r in recs[:9_500]]
    receipts_path = tmp_path / "r.jsonl"
    shadow.compare_shadow(plan=plan, actual_dispatches=actuals,
                          receipts_path=receipts_path)
    envs = [json.loads(l) for l in
            receipts_path.read_text(encoding="utf-8").splitlines()
            if l.strip()]
    classified = [(e["payload"]["task_id"], e["payload"]["class"],
                   e["payload"]["planned"], e["payload"]["actual"])
                  for e in envs]
    report = shadow.coverage_report(plans=[plan], classified=classified)
    dt = time.monotonic() - t0
    assert dt < 30, f"10k comparator took {dt:.1f}s -- scaling defect"
    assert report["coverage"] is not None
    assert 0.9 <= report["coverage"] <= 1.0, report["coverage"]
    print(f"\n10k comparator: {dt:.2f}s, coverage={report['coverage']:.3f}")


# ------------------------------------------------------------------
# I. Receipt old-schema migration (READ-ONLY: envelope.py out of scope)
# ------------------------------------------------------------------

def _keyed_env(monkeypatch, tmp_path):
    sys.path.insert(0, str(COMPUTE_DIR))
    import envelope as E
    keyf = tmp_path / "sigkey"
    keyf.write_text("ab" * 32, encoding="utf-8")
    monkeypatch.setenv("PL_SIG_KEY", str(keyf))
    return E


def test_11d_old_schema_rejected(monkeypatch, tmp_path):
    """A v0 receipt presented to the v1 verifier fails closed with an
    exact version error -- never silently migrated or accepted."""
    E = _keyed_env(monkeypatch, tmp_path)
    env = E.wrap(actor="t", claim_id="c1", status="established",
                 payload={"a": 1}, ts="2026-10-09T12:00:00Z")
    E.verify(env)  # sanity: v1 verifies
    old = dict(env)
    old["env"] = "lucidota-receipt/0"
    with pytest.raises(E.EnvelopeError, match="unsupported env version"):
        E.verify(old)
    missing = dict(env)
    del missing["env"]
    with pytest.raises(E.EnvelopeError, match="unsupported env version"):
        E.verify(missing)


def test_11d_extra_field_postwrap(monkeypatch, tmp_path):
    """A field injected after wrapping fails closed (sig/seal bind the
    exact field set) -- no silent field tolerance."""
    E = _keyed_env(monkeypatch, tmp_path)
    env = E.wrap(actor="t", claim_id="c1", status="claimed",
                 payload={"a": 1}, ts="2026-10-09T12:00:00Z")
    injected = dict(env)
    injected["injected"] = "x"
    with pytest.raises(E.EnvelopeError):
        E.verify(injected)


def test_11d_chain_mixed_versions(monkeypatch, tmp_path):
    """verify_chain over [v1, v0] fails closed naming the bad index."""
    E = _keyed_env(monkeypatch, tmp_path)
    e1 = E.wrap(actor="t", claim_id="c1", status="established",
                payload={"a": 1}, prev_hash=E.GENESIS,
                ts="2026-10-09T12:00:00Z")
    e2 = E.wrap(actor="t", claim_id="c2", status="established",
                payload={"b": 2}, prev_hash=e1["seal"],
                ts="2026-10-09T12:00:01Z")
    e2_bad = dict(e2)
    e2_bad["env"] = "lucidota-receipt/0"
    with pytest.raises(E.EnvelopeError, match="envelope 1"):
        E.verify_chain([e1, e2_bad])
