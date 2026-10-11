"""Red-team cycle 8E: quota coordinator crash with in-flight reservations
+ provider/pool wiring.

C8E-001 [MED] FIXED: the live dispatch loop hardcoded provider=None at
    the quota guard, so the --provider override never reached pool
    resolution -- a --live DeepSeek run silently spent the NVIDIA tier
    pool's quota while calling DeepSeek's API (misaccounting). And no
    DeepSeek pool was seeded at all. Now: canonical provider namespace
    (adapter ids "gemini-direct"/"deepseek" -> plan ids "gemini"/
    "deepseek"), pool_for normalizes and fails closed on mismatch, the
    driver passes the effective provider (--provider wins, else the
    adapter's provider_id), --provider builds a real override plan, and
    the deepseek pool is seeded (limit 6, provenance "adapter-policy",
    mirroring the adapter's own <=6 RPM pacing).
    Recorded (R21): terminal log events for unknown reservation ids are
    silently ignored at replay (defensible: idempotent terminals; the
    log's threat model is crashes, not adversarial writers).

Crash-recovery attacks (all against replay_log):
    QC-1 kill with in-flight deepseek reservations: held accounting exact.
    QC-2 torn tail: skipped + anomaly, accounting exact.
    QC-3 byzantine lines: unknown pool / unknown event / missing keys /
        non-object / bad actual_units -> anomalies, pools unaffected.
    QC-4 double replay: no double-hold.
    QC-5 expired-at-replay: rebuilt as expired, never re-held.

0 provider calls.
"""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import allocate  # noqa: E402
import driver_guards as dg  # noqa: E402


def _ds_pool():
    return allocate.pool_id_for_provider("deepseek")


def _ds_guard(log_path):
    coord = allocate.QuotaCoordinator(log_path=log_path)
    pid = _ds_pool()
    plan = {t: {"provider": "deepseek", "pool_id": pid} for t in (1, 2, 3)}
    return dg.QuotaGuard(coord, provider_plan=plan), coord, pid


def _req(task, attempt, units=1, key=""):
    return {"task_id": task, "attempt_id": attempt, "units": units,
            "minter": "pipeline-driver", "idempotency_key": key}


# -- C8E-001: provider/pool wiring --------------------------------------

def test_8e_mismatch_fails_closed(tmp_path):
    g = dg.QuotaGuard(allocate.QuotaCoordinator(
        log_path=tmp_path / "q.jsonl"))
    with pytest.raises(allocate.AllocatorError, match="mismatch"):
        g.pool_for(3, "deepseek")  # tier 3 plans nvidia
    with pytest.raises(allocate.AllocatorError, match="mismatch"):
        g.reserve_for_dispatch("t", 3, "a1", provider="deepseek")


def test_8e_alias_normalized(tmp_path):
    g = dg.QuotaGuard(allocate.QuotaCoordinator(
        log_path=tmp_path / "q.jsonl"))
    gem = allocate.pool_id_for_provider("gemini")
    assert g.pool_for(1, "gemini-direct") == gem
    nvd = allocate.pool_id_for_provider("nvidia")
    assert g.pool_for(3, "nvidia-nim") == nvd
    with pytest.raises(allocate.AllocatorError, match="mismatch"):
        g.pool_for(2, "gemini")  # tier 2 is nvidia: mismatch


def test_8e_unknown_provider_fails_closed():
    with pytest.raises(allocate.AllocatorError, match="unknown provider"):
        allocate.canonical_provider("openai")
    with pytest.raises(allocate.AllocatorError, match="unknown provider"):
        allocate.canonical_provider(None)


def test_8e_deepseek_pool_seeded():
    # MIXED: pool seeded with policy provenance (PROPERTY); limit==6 pin (CHANGE-DETECTION)
    pools = allocate.seed_pools()["pools"]
    pid = _ds_pool()
    assert pid in pools
    assert pools[pid]["limit"] == 6
    assert pools[pid]["limit_provenance"] == "adapter-policy"
    assert pools[pid]["window_kind"] == "rate-1m"
    # pool_id_for_provider is deterministic and matches the seed.
    assert allocate.pool_id_for_provider("deepseek") == pid


def test_8e_override_plan_reserves_deepseek(tmp_path):
    g, coord, pid = _ds_guard(tmp_path / "q.jsonl")
    r = g.reserve_for_dispatch("t1", 3, "a1", provider="deepseek")
    assert "reservation" in r
    assert r["reservation"]["pool_id"] == pid
    assert coord.pools[pid]["held"] == 1
    # adapter alias works too
    r2 = g.reserve_for_dispatch("t2", 3, "a2", provider="deepseek")
    assert "reservation" in r2


# -- crash recovery ------------------------------------------------------

def test_8e_crash_replay_inflight(tmp_path):
    """Kill with in-flight deepseek reservations: replay restores exact
    held accounting; terminal states are not re-held."""
    log = tmp_path / "q.jsonl"
    g, coord, pid = _ds_guard(log)
    r1 = coord.reserve(pid, _req("t1", "a1", 2, key="k1"))
    r2 = coord.reserve(pid, _req("t2", "a2", 1, key="k2"))
    r3 = coord.reserve(pid, _req("t3", "a3", 3, key="k3"))
    assert coord.pools[pid]["held"] == 6
    coord.reconcile(r1["reservation_id"], 2)   # consumed
    coord.release(r2["reservation_id"])        # released
    # r3 stays reserved (in-flight). Crash: drop the coordinator.
    del g, coord
    rc = allocate.QuotaCoordinator.replay_log(log)
    assert rc.replay_anomalies == []
    assert rc.pools[pid]["held"] == 3
    assert rc.pools[pid]["consumed"] == 2
    assert rc.reservations[r3["reservation_id"]]["state"] == "reserved"
    # idempotency index rebuilt: repeating a resolved key never re-spends.
    again = rc.reserve(pid, _req("t3", "a3", 3, key="k3"))
    assert again["reservation_id"] == r3["reservation_id"]
    assert rc.pools[pid]["held"] == 3


def test_8e_crash_torn_tail(tmp_path):
    log = tmp_path / "q.jsonl"
    _, coord, pid = _ds_guard(log)
    coord.reserve(pid, _req("t1", "a1", 2, key="k1"))
    with open(log, "ab") as fh:
        fh.write(b'{"event": "rese')  # kill mid-append
    rc = allocate.QuotaCoordinator.replay_log(log)
    assert any("torn/corrupt" in a for a in rc.replay_anomalies)
    assert rc.pools[pid]["held"] == 2  # torn reserved never confirmed


def test_8e_crash_byzantine_lines(tmp_path):
    log = tmp_path / "q.jsonl"
    _, coord, pid = _ds_guard(log)
    coord.reserve(pid, _req("t1", "a1", 1, key="k1"))
    bad = [
        {"event": "reserved", "reservation_id": "evil1",
         "pool_id": "pool-nope", "units": 100, "state": "reserved"},
        {"event": "reserved", "reservation_id": "evil2",
         "pool_id": pid},  # missing units/state
        {"event": "melt_down", "x": 1},          # unknown event
        ["not", "an", "object"],                 # non-object
        {"event": "consumed", "reservation_id": "ghost",
         "actual_units": 5},                     # unknown id: ignored
        {"event": "reserved", "reservation_id": "evil3",
         "pool_id": pid, "units": -4, "state": "reserved"},
        {"event": "consumed", "reservation_id": "evil4",
         "actual_units": -1},                    # bad actual_units
    ]
    with open(log, "a", encoding="utf-8") as fh:
        for b in bad:
            fh.write(json.dumps(b) + "\n")
    rc = allocate.QuotaCoordinator.replay_log(log)
    assert rc.pools[pid]["held"] == 1  # only the honest reservation
    assert rc.pools[pid]["consumed"] == 0
    assert len(rc.replay_anomalies) >= 5  # unknown-id consumed is ignored
    assert not any("ghost" in a for a in rc.replay_anomalies)


def test_8e_double_replay_no_double_hold(tmp_path):
    log = tmp_path / "q.jsonl"
    _, coord, pid = _ds_guard(log)
    coord.reserve(pid, _req("t1", "a1", 2, key="k1"))
    rc1 = allocate.QuotaCoordinator.replay_log(log)
    rc2 = allocate.QuotaCoordinator.replay_log(log)
    assert (rc1.pools[pid]["held"], rc2.pools[pid]["held"]) == (2, 2)
    assert rc1.replay_anomalies == rc2.replay_anomalies == []


def test_8e_expired_not_resurrected(tmp_path):
    log = tmp_path / "q.jsonl"
    _, coord, pid = _ds_guard(log)
    r = coord.reserve(pid, _req("t1", "a1", 2, key="k1"))
    # Backdate the reservation's TTL in the log (simulates a crash long
    # after the hold expired).
    lines = log.read_text(encoding="utf-8").splitlines()
    rec = json.loads(lines[0])
    rec["expires_ts"] = "2020-01-01T00:00:00Z"
    lines[0] = json.dumps(rec, sort_keys=True, separators=(",", ":"))
    log.write_text("\n".join(lines) + "\n", encoding="utf-8")
    rc = allocate.QuotaCoordinator.replay_log(log)
    assert rc.reservations[r["reservation_id"]]["state"] == "expired"
    assert rc.pools[pid]["held"] == 0
