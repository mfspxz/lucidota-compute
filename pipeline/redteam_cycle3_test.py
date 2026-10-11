"""Red-team cycle 3 vs ~/workspace/compute/pipeline/.

New attacks (not repeating cycles 1-2 or wave 5): cross-module property
fuzz (parse -> partition -> assign -> schedule, 30 seeded trials),
concurrency races (64-thread reserve, 16-thread idempotency),
kill-and-replay crash recovery, cross-crash idempotency, determinism,
driver-guard edges, prompt-registry tamper surface, envelope tamper,
release/sweep idempotency. Fake providers / virtual time only.
0 real provider calls.

t_ = behavior lock (verified deterministic). rt3_ = attack; a failing
rt3_ before a fix = confirmed defect.
"""

import hashlib
import random
import threading
from datetime import datetime, timezone
from pathlib import Path

import pytest

UTC = timezone.utc


def _now():
    return datetime(2026, 10, 9, tzinfo=UTC)


def _coord(log_path=None):
    from pipeline.allocate import QuotaCoordinator
    c = QuotaCoordinator(log_path=log_path, now_fn=_now)
    c.pools["p"] = {"limit": 100000, "held": 0, "consumed": 0}
    return c


# ---------------------------------------------------------------------------
# Property fuzz: 30 seeded trials through parse->partition->assign->schedule
# ---------------------------------------------------------------------------

def _random_work_order(rng):
    n = rng.randint(1, 8)
    types = ["generic", "codegen", "longform", "research", "calculate"]
    lines = ["Objective: fuzz", "", "Development rules:", "- be nice", ""]
    for i in range(1, n + 1):
        lines.append(f"Goal {i} [{rng.choice(types)}]: title {i}")
        if rng.random() < 0.4 and i > 1:
            deps = rng.sample(range(1, i), rng.randint(1, min(2, i - 1)))
            lines.append(f"Depends-On: {', '.join(map(str, deps))}")
        if rng.random() < 0.3:
            lines.append(f"Group: g{rng.randint(1, 2)}")
        if rng.random() < 0.2:
            lines.append(f"Done-When: check-{i}")
        lines.append("body text")
        lines.append("")
    return "\n".join(lines)


def _govern_ok(proposal):
    return {"allowed": True, "governor_receipt_ref": "grr-test"}


def test_rt3_001_fuzz_chain_never_raises():
    """30 seeded trials: every valid random work order flows end to end."""
    from pipeline.workorder import parse_workorder
    from pipeline.partition import partition_checklist
    from pipeline.allocate import assign_tiered, schedule_order
    rng = random.Random(20261009)
    total_units = 0
    for trial in range(30):
        pw, errs = parse_workorder(_random_work_order(rng))
        assert pw is not None, f"trial {trial}: {errs}"
        units = partition_checklist({"goals": [g.to_dict() for g in pw.goals]})
        envs = [dict(u, assignment_id=u["unit_id"]) for u in units]
        coord = _coord()
        allocs = assign_tiered(envs, [], None, coord.snapshot(),
                               govern_fn=_govern_ok, coordinator=coord)
        order = schedule_order(allocs, terminal_results={})
        assert len(order) == len(allocs) == len(units), f"trial {trial}"
        assert all(a["tier"] == 3 for a in order)
        assert all(a.get("reservation_id") for a in allocs)
        assert all(a.get("governor_receipt_ref") for a in allocs)
        total_units += len(units)
    assert total_units > 0, "fuzz was vacuous: no units ever produced"


def test_rt3_002_dependent_goals_not_t3():
    """Dependent goals are not standalone: they route to tier-2 bundles,
    never tier-3 units. 25 standalone + 25 chained -> exactly 25 units."""
    from pipeline.workorder import parse_workorder
    from pipeline.partition import partition_checklist
    lines = ["Objective: fuzz", "", "Development rules:", "- r", ""]
    for i in range(1, 26):
        lines += [f"Goal {i}: t{i}", "z" * 4000, ""]
    for i in range(26, 51):
        lines += [f"Goal {i}: t{i}", f"Depends-On: {i - 1}", "z" * 4000, ""]
    pw, errs = parse_workorder("\n".join(lines))
    assert pw is not None, errs
    units = partition_checklist({"goals": [g.to_dict() for g in pw.goals]})
    assert len(units) == 25
    assert {u["goal_n"] for u in units} == set(range(1, 26))


# ---------------------------------------------------------------------------
# Concurrency: reserve race + idempotency race
# ---------------------------------------------------------------------------

def test_rt3_003_reserve_race_single_winner():
    from pipeline.allocate import QuotaCoordinator
    c = QuotaCoordinator(now_fn=_now)
    c.pools["p"] = {"limit": 1, "held": 0, "consumed": 0}
    wins, refusals = [], []

    def grab(i):
        r = c.reserve("p", {"task_id": f"t{i}", "units": 1, "minter": "a"})
        (wins if r.get("reservation_id") else refusals).append(i)

    ts = [threading.Thread(target=grab, args=(i,)) for i in range(64)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    assert len(wins) == 1 and len(refusals) == 63
    assert c.pools["p"]["held"] == 1  # never overspent


def test_rt3_004_idempotency_race_single_reservation():
    from pipeline.allocate import QuotaCoordinator
    c = QuotaCoordinator(now_fn=_now)
    c.pools["p"] = {"limit": 100, "held": 0, "consumed": 0}
    ids = []

    def grab(i):
        r = c.reserve("p", {"task_id": "t", "units": 1, "minter": "a",
                            "idempotency_key": "k"})
        ids.append(r.get("reservation_id"))

    ts = [threading.Thread(target=grab, args=(i,)) for i in range(16)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    assert len(set(ids)) == 1 and c.pools["p"]["held"] == 1


# ---------------------------------------------------------------------------
# Crash recovery: kill-and-replay, idempotency survives the crash
# ---------------------------------------------------------------------------

def test_rt3_005_replay_restores_accounting(tmp_path):
    from pipeline.allocate import QuotaCoordinator, seed_pools
    log = tmp_path / "ledger.jsonl"
    pid = next(iter(seed_pools()["pools"]))
    c = QuotaCoordinator(log_path=log, now_fn=_now)
    r1 = c.reserve(pid, {"task_id": "t1", "units": 3, "minter": "a",
                         "idempotency_key": "k1"})
    r2 = c.reserve(pid, {"task_id": "t2", "units": 2, "minter": "a"})
    c.reconcile(r1["reservation_id"], 3)
    c.release(r2["reservation_id"])
    snap1 = c.snapshot()[pid]
    c2 = QuotaCoordinator.replay_log(log, now_fn=_now)
    snap2 = c2.snapshot()[pid]
    assert (snap1["held"], snap1["consumed"]) == (snap2["held"],
                                                 snap2["consumed"]) == (0, 3)


def test_rt3_006_idempotency_survives_crash(tmp_path):
    from pipeline.allocate import QuotaCoordinator
    from pipeline.allocate import seed_pools
    log = tmp_path / "ledger.jsonl"
    pid = next(iter(seed_pools()["pools"]))
    c = QuotaCoordinator(log_path=log, now_fn=_now)
    r1 = c.reserve(pid, {"task_id": "t1", "units": 3, "minter": "a",
                         "idempotency_key": "k1"})
    c2 = QuotaCoordinator.replay_log(log, now_fn=_now)
    r3 = c2.reserve(pid, {"task_id": "t1", "units": 3, "minter": "a",
                          "idempotency_key": "k1"})
    assert r3["reservation_id"] == r1["reservation_id"]
    # The reservation is still live (held=3): re-delivery must not spend
    # again -- held unchanged, no second reservation minted.
    assert c2.snapshot()[pid]["held"] == 3
    assert len(c2.reservations) == 1


# ---------------------------------------------------------------------------
# Determinism: identical input -> identical ids
# ---------------------------------------------------------------------------

def test_t_same_work_order_same_id():
    from pipeline.workorder import parse_workorder
    wo = "Objective: x\n\nDevelopment rules:\n- r\n\nGoal 1: T\nb\n"
    pw1, _ = parse_workorder(wo)
    pw2, _ = parse_workorder(wo)
    assert pw1.work_order_id == pw2.work_order_id


# ---------------------------------------------------------------------------
# Release / sweep idempotency
# ---------------------------------------------------------------------------

def test_t_double_release_no_double_free():
    c = _coord()
    r = c.reserve("p", {"task_id": "t", "units": 2, "minter": "a"})
    rid = r["reservation_id"]
    assert c.release(rid) is True and c.pools["p"]["held"] == 0
    assert c.release(rid) is False and c.pools["p"]["held"] == 0


def test_t_sweep_empty_noop():
    c = _coord()
    assert c.sweep_expired() == []


# ---------------------------------------------------------------------------
# Driver guards / retry loop edges
# ---------------------------------------------------------------------------

def test_t_guard_bad_action_raises():
    from pipeline import driver_guards
    from pipeline.worker import AttemptRecord
    rec = AttemptRecord(task_id="t", tier=3, attempt=1, allocation_ref="a",
                        artifact_ref="b", check_result_ref=None,
                        terminal_state="running")
    with pytest.raises(ValueError, match="not a driver outcome"):
        driver_guards.apply_terminal_state(rec, "bogus")
    assert driver_guards.apply_terminal_state(rec, "ok").terminal_state == \
        "completed"


def test_t_retryloop_exhaustion_dead_letters():
    from pipeline.driver_guards import RetryLoop
    rl = RetryLoop(max_attempts=5)
    assert rl.handle_failure("t", 3, "RETRYABLE", 5, (),
                            reason="x")["action"] == "dead_letter"
    assert rl.handle_failure("t", 3, "PERMANENT", 1, (),
                            reason="x")["action"] == "failed"


# ---------------------------------------------------------------------------
# Prompt registry: tamper surface
# ---------------------------------------------------------------------------

def test_t_prompt_version_ordering():
    # CHANGE-DETECTION: pins version ordering; update freely on behavior change; never cite as proof
    from pipeline.prompts import _version_key
    assert sorted(["2", "10", "1.2.3", "1.10"],
                  key=_version_key) == ["1.2.3", "1.10", "2", "10"]


def test_t_prompt_tamper_rejected():
    from pipeline.prompts import PromptRegistry
    reg = PromptRegistry()
    reg.register("p", "1", "text one",
                 hashlib.sha256(b"text one").hexdigest())
    with pytest.raises(ValueError, match="immutable prompt"):
        reg.register("p", "1", "TAMPERED",
                     hashlib.sha256(b"TAMPERED").hexdigest())


def test_t_prompt_unknown_pin_keyerror():
    from pipeline.prompts import PromptRegistry
    with pytest.raises(KeyError, match="unknown prompt"):
        PromptRegistry().pin("nope")


def test_t_prompt_wrong_sha_rejected():
    from pipeline.prompts import PromptRegistry
    with pytest.raises(ValueError, match="sha256 mismatch"):
        PromptRegistry().register("q", "1", "text", "0" * 64)


def test_t_prompt_pin_returns_latest():
    # CHANGE-DETECTION: pins latest-version resolution; update freely on behavior change; never cite as proof
    from pipeline.prompts import PromptRegistry
    reg = PromptRegistry()
    reg.register("p", "1", "one", hashlib.sha256(b"one").hexdigest())
    reg.register("p", "2", "two", hashlib.sha256(b"two").hexdigest())
    ver, sha = reg.pin("p")
    assert ver == "2" and sha == hashlib.sha256(b"two").hexdigest()


# ---------------------------------------------------------------------------
# Parser: self-dependency + empty group
# ---------------------------------------------------------------------------

def test_t_self_depends_on_rejected():
    from pipeline.workorder import parse_workorder
    pw, errs = parse_workorder(
        "Objective: x\n\nDevelopment rules:\n- r\n\nGoal 1: T\nDepends-On: 1\nb\n")
    assert pw is None
    assert any("depends-on itself" in e for e in errs)


def test_t_empty_group_rejected():
    from pipeline.workorder import parse_workorder
    pw, errs = parse_workorder(
        "Objective: x\n\nDevelopment rules:\n- r\n\nGoal 1: T\nGroup: \nb\n")
    assert pw is None
    assert any("empty group id" in e for e in errs)


# ---------------------------------------------------------------------------
# Envelope: tamper breaks the chain
# ---------------------------------------------------------------------------

def test_t_envelope_tamper_breaks_chain():
    import copy
    try:
        import envelope as E
    except ImportError:
        from pipeline import envelope as E
    env = E.wrap("actor", "id1", "claimed", {"x": 1},
                 prev_hash="0" * 64, ts="2026-10-09T00:00:00+00:00")
    bad = copy.deepcopy(env)
    bad["payload"]["x"] = 999
    with pytest.raises(Exception, match="chain break|seal"):
        E.verify_chain([env, bad])
