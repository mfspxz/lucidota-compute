"""PIPE-004 acceptance tests: tiered Assign + Schedule + quota math.

0 provider calls. Simulated clock, concurrent property test, kill-and-replay.
Run: cd ~/workspace/compute/pipeline && python3 -m pytest allocate_test.py -q
"""

import json
import sys
import threading
from datetime import datetime, timezone

import pytest

sys.path.insert(0, ".")
import allocate
from allocate import (
    AllocatorError,
    NumericContractViolation,
    QuotaCoordinator,
    TierViolation,
    UNMEASURED,
    assemble_t1_kit,
    assign_tiered,
    schedule_order,
    seed_pools,
)

RUN = "run-test-001"


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

class Clock:
    def __init__(self):
        self.t = datetime(2026, 1, 1, tzinfo=timezone.utc)

    def now(self):
        return self.t

    def advance(self, seconds):
        from datetime import timedelta
        self.t = self.t + timedelta(seconds=seconds)


def make_clock():
    return Clock()


def coord(tmp_path, clock=None):
    return QuotaCoordinator(log_path=str(tmp_path / "reservations.jsonl"),
                            now_fn=clock.now if clock else None)


def stub_governor(allowed=True, code="BUDGET_EXCEEDED"):
    calls = []

    def fn(proposal):
        calls.append(proposal)
        if allowed:
            return {"allowed": True,
                    "governor_receipt_ref": "gov-stub-" + proposal["task_id"][-6:],
                    "reason_code": None}
        return {"allowed": False, "governor_receipt_ref": "", "reason_code": code}

    fn.calls = calls
    return fn


def t3_envelope(i, goal_n=1):
    return {
        "schema": "lucidota-sched/1#worker-assignment-envelope",
        "assignment_id": f"was-{'%012x' % i}",
        "run_id": RUN, "task_id": f"task-{'%012x' % i}",
        "attempt_id": f"att-{'%012x' % i}", "tier": 3,
        "envelope_id": f"wre-{'%012x' % i}",
        "context_scope": {
            "item_id": str(goal_n),
            "rule_text": "preserve existing work",
            "inputs": f"inputs for goal {goal_n}",
            "expected_output": f"output for goal {goal_n}",
        },
        "completion_condition": "single check resolves to pass|fail + evidence pointer",
    }


def t2_bundle(i, t3_refs):
    return {
        "schema": "lucidota-sched/1#worker-assignment-envelope",
        "assignment_id": f"was-b{'%011x' % i}",
        "run_id": RUN, "task_id": f"task-b{'%011x' % i}",
        "attempt_id": f"att-b{'%011x' % i}", "tier": 2,
        "envelope_id": f"wre-b{'%011x' % i}",
        "bundle_id": f"t2-b{'%010x' % i}",
        # Canonical gate key: top-level "t3_result_refs" (as emitted by
        # partition.group_related). No adapter, no context_scope nesting.
        "t3_result_refs": list(t3_refs),
        "depends_on_bundles": [],
        "context_scope": {
            "item_ids": ["1", "2"],
            "shared_context": "shared",
        },
        "completion_condition": "every member item consumed + group output produced",
    }


def typed_wo():
    return {
        "work_order_id": "wo-abcdef123456",
        "objective": "implement the scheduler improvement",
        "goals": [
            {"n": 1, "title": "inspect adapters"},
            {"n": 2, "title": "bounded dispatch"},
            {"n": 3, "title": "rate-limit enforcement"},
        ],
    }


def demo_assignments(tmp_path, clock):
    """3 T3 + 2 T2 + 1 T1 kit, assigned through a stub governor."""
    c = coord(tmp_path, clock)
    t3s = [t3_envelope(i, goal_n=i + 1) for i in range(3)]
    t2s = [t2_bundle(10 + i, [f"chk-t3-{j}"]) for i, j in [(0, 0), (1, 1)]]
    kit = assemble_t1_kit(typed_wo(), ["chk-t2-0", "chk-t2-1"],
                          ["ev-1"], "sha256:specs", "sha256:constraints",
                          run_id=RUN)
    gov = stub_governor()
    refusals = []
    allocs = assign_tiered(t3s, t2s, kit, c.snapshot(), govern_fn=gov,
                           coordinator=c, now_fn=clock.now,
                           refusals_out=refusals)
    return c, gov, refusals, allocs, t3s, t2s, kit


# ---------------------------------------------------------------------------
# Assign: tiered demo + governor receipts
# ---------------------------------------------------------------------------

def test_assign_tiered_demo_3t3_2t2_1t1(tmp_path):
    """MIXED: every allocation cites a governor receipt is a property; exact tier list and schema pins are change-detection"""
    clock = make_clock()
    c, gov, refusals, allocs, t3s, t2s, kit = demo_assignments(tmp_path, clock)
    assert len(allocs) == 6, f"expected 6 allocations, got {len(allocs)}"
    assert refusals == []
    assert len(gov.calls) == 6  # every allocation consulted the governor
    tiers = sorted(a["tier"] for a in allocs)
    assert tiers == [1, 2, 2, 3, 3, 3]
    for a in allocs:
        assert a["tier"] in (1, 2, 3)
        assert a["governor_receipt_ref"], "every allocation cites a governor receipt"
        assert a["reservation_id"].startswith("rsv-")
        assert a["decided_at"].endswith("Z")


def test_tier_outside_123_rejected(tmp_path):
    """PROPERTY: tier contract enforced; no fourth tier"""
    clock = make_clock()
    c = coord(tmp_path, clock)
    bad = t3_envelope(99)
    bad["tier"] = 4
    with pytest.raises(TierViolation):
        assign_tiered([bad], [], None, c.snapshot(),
                      govern_fn=stub_governor(), coordinator=c, now_fn=clock.now)
    bad["tier"] = 0
    with pytest.raises(TierViolation):
        assign_tiered([bad], [], None, c.snapshot(),
                      govern_fn=stub_governor(), coordinator=c, now_fn=clock.now)


def test_govern_denial_produces_refusal_with_reason_code(tmp_path):
    """MIXED: denial becomes refusal is a property; the exact reason code is vocabulary"""
    clock = make_clock()
    c = coord(tmp_path, clock)
    gov = stub_governor(allowed=False, code="BUDGET_EXCEEDED")
    refusals = []
    allocs = assign_tiered([t3_envelope(1)], [], None, c.snapshot(),
                           govern_fn=gov, coordinator=c, now_fn=clock.now,
                           refusals_out=refusals)
    assert allocs == []
    assert len(refusals) == 1
    assert refusals[0]["reason_code"] == "BUDGET_EXCEEDED"


def test_govern_exception_fails_closed(tmp_path):
    """MIXED: governor exception fails closed is a property; UNAVAILABLE is vocabulary"""
    clock = make_clock()
    c = coord(tmp_path, clock)

    def boom(proposal):
        raise RuntimeError("governor down")

    refusals = []
    allocs = assign_tiered([t3_envelope(1)], [], None, c.snapshot(),
                           govern_fn=boom, coordinator=c, now_fn=clock.now,
                           refusals_out=refusals)
    assert allocs == []
    assert refusals[0]["reason_code"] == "UNAVAILABLE"


def test_govern_allow_without_receipt_refused(tmp_path):
    """MIXED: allow-without-receipt refused is a property; UNMAPPED_REASON is vocabulary"""
    clock = make_clock()
    c = coord(tmp_path, clock)
    gov = lambda proposal: {"allowed": True, "governor_receipt_ref": "",
                            "reason_code": None}
    refusals = []
    allocs = assign_tiered([t3_envelope(1)], [], None, c.snapshot(),
                           govern_fn=gov, coordinator=c, now_fn=clock.now,
                           refusals_out=refusals)
    assert allocs == []  # allow without a receipt is not an allocation
    assert refusals[0]["reason_code"] == "UNMAPPED_REASON"


# ---------------------------------------------------------------------------
# Schedule: structural T3 -> T2 -> T1 gating
# ---------------------------------------------------------------------------

def test_schedule_order_holds_t2_until_t3_terminal(tmp_path):
    """PROPERTY: T2 gated until T3 terminal"""
    clock = make_clock()
    c, gov, refusals, allocs, t3s, t2s, kit = demo_assignments(tmp_path, clock)
    # Nothing terminal: only T3 schedulable.
    ready = schedule_order(allocs, {})
    assert sorted(a["tier"] for a in ready) == [3, 3, 3]
    # One T3 ref terminal: only its bundle unlocks.
    ready = schedule_order(allocs, {"chk-t3-0": {"pass": True}})
    assert sorted(a["tier"] for a in ready) == [2, 3, 3, 3]
    # Both T3 refs terminal: both bundles unlock; T1 still held (no T2 terminal).
    ready = schedule_order(allocs, {"chk-t3-0": {}, "chk-t3-1": {}})
    assert sorted(a["tier"] for a in ready) == [2, 2, 3, 3, 3]


def test_schedule_order_holds_t1_until_all_t2_terminal_and_evidence(tmp_path):
    """PROPERTY: T1 gated until T2 terminal plus evidence"""
    clock = make_clock()
    c, gov, refusals, allocs, t3s, t2s, kit = demo_assignments(tmp_path, clock)
    terminal = {"chk-t3-0": {}, "chk-t3-1": {},
                "chk-t2-0": {"pass": True}, "chk-t2-1": {"pass": False}}
    ready = schedule_order(allocs, terminal)
    assert sorted(a["tier"] for a in ready) == [1, 2, 2, 3, 3, 3]
    # T1 kit without evidence refs is held even when all T2 are terminal.
    kit2 = assemble_t1_kit(typed_wo(), ["chk-t2-0", "chk-t2-1"], [],
                           "sha256:specs", "sha256:constraints", run_id=RUN)
    gov2 = stub_governor()
    allocs2 = assign_tiered([], [], kit2, c.snapshot(), govern_fn=gov2,
                            coordinator=c, now_fn=clock.now)
    ready2 = schedule_order(allocs2, terminal)
    assert ready2 == []


def test_schedule_order_is_deterministic(tmp_path):
    """PROPERTY: schedule order deterministic; T3 before T2 before T1"""
    clock = make_clock()
    c, gov, refusals, allocs, t3s, t2s, kit = demo_assignments(tmp_path, clock)
    terminal = {"chk-t3-0": {}, "chk-t3-1": {},
                "chk-t2-0": {}, "chk-t2-1": {}}
    first = [a["task_id"] for a in schedule_order(allocs, terminal)]
    for _ in range(3):
        assert [a["task_id"] for a in schedule_order(allocs, terminal)] == first
    # Structural order: all T3 before T2 before T1.
    tiers = [a["tier"] for a in schedule_order(allocs, terminal)]
    assert tiers == sorted(tiers, key={3: 0, 2: 1, 1: 2}.get)


def test_t2_gate_raw_partition_envelope():
    # Regression: the T2 gate must fire on RAW partition envelopes (no
    # adapter). Raw bundles carry top-level "t3_result_refs" and no
    # context_scope; the old context_scope["tier3_result_refs"] reader left
    # the gate inert on them.
    """MIXED: gate holds until ref terminal is a property; raw-envelope shape is a regression pin"""
    from workorder import parse_workorder
    from partition import group_related, partition_checklist
    text = (
        "Objective: raw gate proof.\n\n"
        "Development rules:\n- Preserve existing work.\n\n"
        "Goal 1 [inspect]: first.\nDone-When: one done\n\n"
        "Goal 2 [implement]: second.\nDepends-On: 1\nDone-When: two done\n"
    )
    pw, errors = parse_workorder(text, created_by="test")
    assert pw is not None and errors == []
    pw_dict = pw.to_dict()
    t3_units = partition_checklist(pw_dict)
    bundles = group_related(pw_dict, t3_units)
    assert len(t3_units) == 1 and len(bundles) == 1
    bundle = bundles[0]
    assert "context_scope" not in bundle  # raw: no adapter ran
    assert bundle["t3_result_refs"] == [t3_units[0]["unit_id"]]
    alloc = {"tier": 2, "task_id": "task-raw1", "assignment": bundle}
    assert schedule_order([alloc], {}) == []  # gate holds: ref not terminal
    terminal = {t3_units[0]["unit_id"]: {"pass": True}}
    assert schedule_order([alloc], terminal) == [alloc]  # gate releases


def test_inter_bundle_depends_on_blocks():
    # Bundle B's group depends on bundle A's goals: B waits until A's own
    # t3_result_refs are terminal.
    """PROPERTY: inter-bundle dependency gating"""
    a = t2_bundle(20, ["chk-a-0"])
    a["bundle_id"] = "t2-aaaa000001"
    b = t2_bundle(21, [])
    b["bundle_id"] = "t2-bbbb000002"
    b["depends_on_bundles"] = ["t2-aaaa000001"]
    allocs = [
        {"tier": 2, "task_id": "task-a", "assignment": a},
        {"tier": 2, "task_id": "task-b", "assignment": b},
    ]
    assert schedule_order(allocs, {}) == []  # A waits on chk-a-0, B on A
    ready = schedule_order(allocs, {"chk-a-0": {"pass": True}})
    assert [x["task_id"] for x in ready] == ["task-a", "task-b"]


def test_unknown_dep_bundle_blocks():
    # Fail-closed: a depends_on_bundles entry naming a bundle absent from
    # this batch blocks scheduling (unverifiable dependency).
    """PROPERTY: unverifiable dependency blocks fail-closed"""
    b = t2_bundle(22, [])
    b["depends_on_bundles"] = ["t2-missing-nope"]
    allocs = [{"tier": 2, "task_id": "task-c", "assignment": b}]
    assert schedule_order(allocs, {"anything": {}}) == []


# ---------------------------------------------------------------------------
# Quota math: no double-spend, TTL sweep, reconcile, replay
# ---------------------------------------------------------------------------

def _small_pool(tmp_path, clock, limit):
    c = coord(tmp_path, clock)
    pid = "pool-test-%s" % "0" * 12
    c.pools = {pid: {
        "schema": "lucidota-sched/1#quota-pool", "pool_id": pid,
        "profile_id": "test", "window_kind": "rate-1m", "limit": limit,
        "limit_provenance": "measured", "held": 0, "consumed": 0,
        "tpm_in_limit": UNMEASURED, "tpm_out_limit": UNMEASURED,
        "concurrency_limit": UNMEASURED}}
    return c, pid


def test_no_double_spend_32_concurrent_reservers(tmp_path):
    # NOTE: concurrent.futures is deliberately avoided here --
    # ~/workspace/compute/queue.py (anchor component) shadows stdlib `queue`
    # when compute/ lands on sys.path under pytest, which breaks
    # concurrent.futures.thread's `import queue`. Raw threads test the same
    # atomicity property.
    """PROPERTY: no double-spend under concurrency; never exceeds limit; unique ids"""
    clock = make_clock()
    c, pid = _small_pool(tmp_path, clock, limit=10)
    results = []
    results_lock = threading.Lock()

    def one(i):
        r = c.reserve(pid, {"task_id": f"task-{i:04d}", "attempt_id": f"att-{i:04d}",
                            "units": 1})
        with results_lock:
            results.append(r)

    threads = [threading.Thread(target=one, args=(i,)) for i in range(32)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    ok = [r for r in results if not r.get("refused")]
    refused = [r for r in results if r.get("refused")]
    assert len(ok) == 10, f"expected exactly 10 reservations, got {len(ok)}"
    assert len(refused) == 22
    assert all(r["reason_code"] == "BUDGET_EXCEEDED" for r in refused)
    snap = c.snapshot()[pid]
    assert snap["held"] <= 10
    assert len({r["reservation_id"] for r in ok}) == 10  # unique ids


def test_double_spend_refused_on_exhausted_pool(tmp_path):
    """PROPERTY: exhausted pool refuses"""
    clock = make_clock()
    c, pid = _small_pool(tmp_path, clock, limit=1)
    r1 = c.reserve(pid, {"task_id": "t1", "attempt_id": "a1", "units": 1})
    assert not r1.get("refused")
    r2 = c.reserve(pid, {"task_id": "t2", "attempt_id": "a2", "units": 1})
    assert r2["refused"] is True
    assert r2["reason_code"] == "BUDGET_EXCEEDED"


def test_sweep_expired(tmp_path):
    """PROPERTY: expired reservations swept; held accounting returns to zero"""
    clock = make_clock()
    c, pid = _small_pool(tmp_path, clock, limit=5)
    r = c.reserve(pid, {"task_id": "t1", "attempt_id": "a1", "units": 2})
    assert c.sweep_expired() == []
    clock.advance(121)  # TTL is 120s
    expired = c.sweep_expired()
    assert expired == [r["reservation_id"]]
    assert c.snapshot()[pid]["held"] == 0
    assert c.reservations[r["reservation_id"]]["state"] == "expired"


def test_release_and_reconcile_accounting(tmp_path):
    """CHANGE-DETECTION: pins release/reconcile accounting transitions"""
    clock = make_clock()
    c, pid = _small_pool(tmp_path, clock, limit=5)
    r1 = c.reserve(pid, {"task_id": "t1", "attempt_id": "a1", "units": 2})
    r2 = c.reserve(pid, {"task_id": "t2", "attempt_id": "a2", "units": 1})
    assert c.release(r1["reservation_id"]) is True
    assert c.snapshot()[pid]["held"] == 1
    assert c.release(r1["reservation_id"]) is False  # not reserved anymore
    rec = c.reconcile(r2["reservation_id"], 1)
    assert rec["state"] == "consumed"
    snap = c.snapshot()[pid]
    assert snap["held"] == 0 and snap["consumed"] == 1


def test_kill_and_replay_rebuilds_accounting(tmp_path):
    """PROPERTY: log replay rebuilds accounting exactly"""
    clock = make_clock()
    log = str(tmp_path / "r.jsonl")
    c = QuotaCoordinator(log_path=log, now_fn=clock.now)
    pid = next(iter(c.pools))
    r1 = c.reserve(pid, {"task_id": "t1", "attempt_id": "a1", "units": 3})
    r2 = c.reserve(pid, {"task_id": "t2", "attempt_id": "a2", "units": 2})
    c.release(r1["reservation_id"])
    c.reconcile(r2["reservation_id"], 2)
    r3 = c.reserve(pid, {"task_id": "t3", "attempt_id": "a3", "units": 4})
    # "Crash": drop all in-memory state, rebuild purely from the log.
    c2 = QuotaCoordinator.replay_log(log, now_fn=clock.now)
    snap = c2.snapshot()[pid]
    assert snap["held"] == 4, snap       # only r3 still reserved
    assert snap["consumed"] == 2, snap   # r2 reconciled with actual=2
    assert c2.reservations[r3["reservation_id"]]["state"] == "reserved"


def test_unmeasured_tpm_refused_never_invented(tmp_path):
    """PROPERTY: unmeasured limits never invented"""
    clock = make_clock()
    c, pid = _small_pool(tmp_path, clock, limit=100)
    r = c.reserve(pid, {"task_id": "t1", "attempt_id": "a1", "units": 1},
                  kind="tpm")
    assert r["refused"] is True
    assert r["reason_code"] == "NO_MEASURED_EVIDENCE"


def test_worker_minter_rejected(tmp_path):
    """PROPERTY: non-driver minter refused as authority violation"""
    clock = make_clock()
    c, pid = _small_pool(tmp_path, clock, limit=100)
    r = c.reserve(pid, {"task_id": "t1", "attempt_id": "a1", "units": 1,
                        "minter": "worker-7"})
    assert r["refused"] is True
    assert r["reason_code"] == "AUTHORITY_VIOLATION"


# ---------------------------------------------------------------------------
# i64 contract (sec 0.2)
# ---------------------------------------------------------------------------

def test_i64_guard_rejects_float_bool_overflow(tmp_path):
    """PROPERTY: numeric contract enforced"""
    clock = make_clock()
    c, pid = _small_pool(tmp_path, clock, limit=100)
    for bad in (1.5, True, 2 ** 70, -(2 ** 63) - 1):
        r = c.reserve(pid, {"task_id": "t", "attempt_id": "a", "units": bad})
        assert r["refused"] is True, f"units={bad!r} should be refused"
        assert r["reason_code"] == "HARD_CONSTRAINT"
    with pytest.raises(NumericContractViolation):
        c.reconcile("rsv-deadbeef1234", 0.5)


# ---------------------------------------------------------------------------
# assemble_t1_kit
# ---------------------------------------------------------------------------

def test_assemble_t1_kit_carries_whole_checklist():
    """MIXED: kit carries whole checklist and leaks no tier-3 fields is a property; exact schema string is a pin"""
    kit = assemble_t1_kit(typed_wo(), ["chk-t2-0"], ["ev-1"],
                          "sha256:specs", "sha256:constraints", run_id=RUN)
    assert kit["schema"] == "lucidota-sched/1#worker-assignment-envelope"
    assert kit["tier"] == 1
    scope = kit["context_scope"]
    assert scope["full_checklist"] == ["1: inspect adapters", "2: bounded dispatch",
                                       "3: rate-limit enforcement"]
    assert scope["objective"] == "implement the scheduler improvement"
    assert scope["tier2_result_refs"] == ["chk-t2-0"]
    assert scope["evidence_refs"] == ["ev-1"]
    assert len(kit["completion_condition"]) <= 512
    # No tier-3-only fields leak into the kit (over-contextualization check).
    assert "item_id" not in scope and "item_ids" not in scope


def test_seed_pools_labels_provenance():
    """CHANGE-DETECTION: pins pool limits and provenance policy values"""
    seed = seed_pools()
    pools = seed["pools"]
    by_profile = {p["profile_id"]: p for p in pools.values()}
    assert by_profile["nvidia-nim-hosted"]["limit"] == 39
    assert by_profile["nvidia-nim-hosted"]["limit_provenance"] == "policy"
    assert by_profile["gemini-direct"]["limit"] == 10
    assert by_profile["gemini-direct"]["limit_provenance"] == "measured"
    for p in pools.values():
        assert p["tpm_in_limit"] is UNMEASURED
        assert p["concurrency_limit"] is UNMEASURED


# ---------------------------------------------------------------------------
# HIGH 2026-10-10: degenerate T1 kit (no T2 tier) must not starve
# ---------------------------------------------------------------------------

def _degen_allocs():
    t3 = [
        {"tier": 3, "task_id": "task-t3a", "unit_ref": "t3-aaa"},
        {"tier": 3, "task_id": "task-t3b", "unit_ref": "t3-bbb"},
    ]
    kit = {
        "tier": 1, "task_id": "task-k1", "unit_ref": "was-k1",
        "assignment": {"context_scope": {"tier2_result_refs": [],
                                        "evidence_refs": [],
                                        "full_checklist": ["1: a", "2: b"]}},
    }
    return t3 + [kit]


def test_schedule_order_degen_kit_held_until_t3_terminal():
    """PROPERTY: degenerate kit held until T3 terminal"""
    allocs = _degen_allocs()
    ready = schedule_order(allocs, {})
    assert [a["task_id"] for a in ready] == ["task-t3a", "task-t3b"]
    ready = schedule_order(allocs, {"t3-aaa": {"check": {"pass": True}}})
    assert [a["task_id"] for a in ready] == ["task-t3a", "task-t3b"]


def test_schedule_order_degen_kit_releases_on_dead_letter():
    # dead_letter is terminal: the kit releases for partial composition
    # instead of ending "blocked: upstream never terminal".
    """PROPERTY: dead_letter is terminal"""
    allocs = _degen_allocs()
    terminal = {"t3-aaa": {"check": {"pass": True}},
                "t3-bbb": {"terminal": "dead_letter"}}
    ready = schedule_order(allocs, terminal)
    assert [a["task_id"] for a in ready] == ["task-t3a", "task-t3b", "task-k1"]


def test_schedule_order_degen_kit_all_completed():
    """PROPERTY: all-terminal releases the kit"""
    allocs = _degen_allocs()
    terminal = {"t3-aaa": {"check": {"pass": True}},
                "t3-bbb": {"check": {"pass": True}}}
    ready = schedule_order(allocs, terminal)
    assert [a["task_id"] for a in ready] == ["task-t3a", "task-t3b", "task-k1"]


# ---------------------------------------------------------------------------
# HIGH J-014 (2026-10-10): reserve() enforces the reservation TTL.
# sweep_expired() had zero production callers, so one hostile reserve
# bricked the pool until process restart. The sweep now runs on the
# reserve path (amortized, same lock).
# ---------------------------------------------------------------------------

def _deepseek_pool():
    return allocate._pool_id_for("deepseek-rpm")


def test_j014_expired_reservations_swept_on_reserve(tmp_path):
    """PROPERTY: J-014: hostile reserve cannot brick the pool; sweep runs on the reserve path"""
    clock = make_clock()
    c = coord(tmp_path, clock)
    pool = _deepseek_pool()
    hostile = c.reserve(pool, {"task_id": "t-evil", "attempt_id": "a1",
                               "units": 6, "minter": "pipeline-driver"})
    assert not hostile.get("refused")
    blocked = c.reserve(pool, {"task_id": "t-good", "attempt_id": "a1",
                               "units": 1, "minter": "pipeline-driver"})
    assert blocked.get("refused")
    assert blocked["reason_code"] == "BUDGET_EXCEEDED"
    clock.advance(300)  # past the 120s TTL
    freed = c.reserve(pool, {"task_id": "t-good", "attempt_id": "a2",
                             "units": 1, "minter": "pipeline-driver"})
    assert not freed.get("refused"), (
        "expired reservations must be swept on the reserve path (J-014)")
    assert c.reservations[hostile["reservation_id"]]["state"] == "expired"


def test_j014_unexpired_still_block(tmp_path):
    """PROPERTY: J-014: unexpired reservations still block"""
    clock = make_clock()
    c = coord(tmp_path, clock)
    pool = _deepseek_pool()
    c.reserve(pool, {"task_id": "t-evil", "attempt_id": "a1",
                     "units": 6, "minter": "pipeline-driver"})
    clock.advance(60)  # within the 120s TTL
    blocked = c.reserve(pool, {"task_id": "t-good", "attempt_id": "a1",
                               "units": 1, "minter": "pipeline-driver"})
    assert blocked.get("refused")
    assert blocked["reason_code"] == "BUDGET_EXCEEDED"


def test_j014_sweep_is_idempotent_and_logged(tmp_path):
    """MIXED: sweep idempotency is a property; the name claims logging but only idempotency is asserted"""
    clock = make_clock()
    c = coord(tmp_path, clock)
    pool = _deepseek_pool()
    r = c.reserve(pool, {"task_id": "t", "attempt_id": "a1",
                         "units": 2, "minter": "pipeline-driver"})
    clock.advance(500)
    first = c.sweep_expired()
    second = c.sweep_expired()
    assert first == [r["reservation_id"]]
    assert second == []
    # A second sweep finds nothing: expired state is terminal for sweep.
    assert c.reservations[r["reservation_id"]]["state"] == "expired"
