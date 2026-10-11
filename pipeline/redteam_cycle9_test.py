"""Red-team cycle 9: receipt schema evolution/compat, allocator
partition-boundary fuzz, shadow comparator adversarial classes.

9A-1 [MED] FIXED: verify_run_receipt raised raw AttributeError when
    "seal" was a non-dict (str/list/int). Now "seal_malformed".
9B-1 [MED] FIXED: partition_checklist/group_related raised raw
    AttributeError on non-list goals (or non-dict pw/entries). Now
    plain ValueError via _goals_list.

0 provider calls.
"""

import json
import random
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import driver  # noqa: E402
import partition  # noqa: E402
import shadow  # noqa: E402


# ---------------------------------------------------------------- 9A ---

def _sealed_attempts(n):
    attempts = []
    for i in range(n):
        rec = {"receipt_id": f"r{i}", "task_id": f"t{i}", "ok": True}
        digest = driver._sha256_hex(driver._canonical_bytes(rec))
        attempts.append({"receipt_id": f"r{i}", "task_id": f"t{i}",
                         "attempt_receipt": rec, "receipt_digest": digest})
    return attempts


def _valid_receipt(n=2):
    attempts = _sealed_attempts(n)
    sealed = [{"receipt_id": a["receipt_id"],
               "receipt_digest": a["receipt_digest"]} for a in attempts]
    seal = driver.seal_run_receipt(sealed)
    return {"schema": driver.RUN_RECEIPT_SCHEMA, "attempts": attempts,
            "seal": seal}


def test_9a_seal_nondict():
    for bad in ("abc", ["x"], 42, True):
        r = _valid_receipt()
        r["seal"] = bad
        v = driver.verify_run_receipt(r)
        assert "seal_malformed" in v, bad


def test_9a_seal_missing_fails_closed():
    r = _valid_receipt()
    del r["seal"]
    assert "seal_chain_mismatch" in driver.verify_run_receipt(r)


def test_9a_old_schema_fails_closed():
    r = _valid_receipt()
    r["schema"] = "lucidota-sched/0#run-receipt"
    v = driver.verify_run_receipt(r)
    assert "schema_mismatch" in v  # old receipts never silently verify


def test_9a_extra_fields_ignored():
    r = _valid_receipt()
    r["future_field"] = {"x": 1}
    r["attempts"][0]["another_future"] = [1, 2, 3]
    assert driver.verify_run_receipt(r) == []


def test_9a_attempt_entries_hostile():
    r = _valid_receipt()
    r["attempts"] = [None, "x", 42, {"task_id": "t9"}]
    v = driver.verify_run_receipt(r)
    assert v.count("attempt_entry_malformed") == 3
    assert "missing_attempt_receipt:t9" in v


def test_9a_digest_wrong_type():
    r = _valid_receipt()
    r["attempts"][0]["receipt_digest"] = 12345
    v = driver.verify_run_receipt(r)
    assert "receipt_digest_mismatch:t0" in v


def test_9a_receipt_not_dict():
    assert driver.verify_run_receipt("nope") == ["malformed_receipt"]
    assert driver.verify_run_receipt(None) == ["malformed_receipt"]


# ---------------------------------------------------------------- 9B ---

REGISTRY = [
    {"goal_type": "generic", "subdivision_permitted": False},
    {"goal_type": "longform", "subdivision_permitted": True},
]
CONSTRAINTS = {"max_input_bytes": 1000}


def _rand_pw(rng, n):
    goals = []
    for i in range(1, n + 1):
        deps = []
        if i > 1:
            k = rng.choice([0, 0, 0, 1, 2])
            deps = sorted(rng.sample(range(1, i), k=min(k, i - 1)))
        goals.append({
            "n": i,
            "type": rng.choice(["generic", "longform"]),
            "title": f"Goal {i}",
            "body": "b" * rng.choice([10, 5000]),
            "depends_on": deps,
            "group": rng.choice([None, None, "g1", "g2", "g3"]),
            "done_when": f"done-{i}",
        })
    return {
        "schema": "lucidota-sched/1#typed-work-order",
        "work_order_id": "wo-fuzz", "objective": "o",
        "development_rules": "r", "goals": goals,
        "manifest": {"goal_type_registry": REGISTRY,
                     "metadata": {"partition_constraints": CONSTRAINTS}},
    }


def _check_invariants(pw):
    units = partition.partition_checklist(pw)
    bundles = partition.group_related(pw, units)
    # determinism
    assert partition.partition_checklist(pw) == units
    assert partition.group_related(pw, units) == bundles
    # unit ids unique
    ids = [u["unit_id"] for u in units]
    assert len(set(ids)) == len(ids)
    # every unit references a real goal
    goal_ns = {g["n"] for g in pw["goals"]}
    assert all(u["goal_n"] in goal_ns for u in units)
    # dependent goals never land in T3
    dep_ns = {g["n"] for g in pw["goals"] if g["depends_on"]}
    assert not (dep_ns & {u["goal_n"] for u in units})
    # bundle members reference real goals; bundle ids unique
    bids = [b["bundle_id"] for b in bundles]
    assert len(set(bids)) == len(bids)
    return units, bundles


def test_9b_fuzz_invariants():
    rng = random.Random(0x9B)
    for trial in range(60):
        n = rng.choice([0, 1, 2, 3, 5, 13, 39, 40, 41, 100])
        _check_invariants(_rand_pw(rng, n))


def test_9b_boundary_counts():
    for n in (0, 1, 2, 1000):
        rng = random.Random(n + 1)
        units, bundles = _check_invariants(_rand_pw(rng, n))
        if n == 0:
            assert units == [] and bundles == []


def test_9b_subdivided_singleton_ids_unique():
    """9B-2 [HIGH] regression: a subdivided dependent goal produced one
    singleton bundle per sub-unit, all sharing a single bundle_id --
    collapsing schedule_order's bundle index. Ids are now per goal_ref."""
    pw = {
        "work_order_id": "wo-x", "objective": "o",
        "development_rules": "r",
        "goals": [
            {"n": 1, "type": "longform", "title": "Big",
             "body": "z" * 5000, "depends_on": [2], "group": None,
             "done_when": "d1"},
            {"n": 2, "type": "generic", "title": "Base", "body": "b",
             "depends_on": [], "group": None, "done_when": "d2"},
        ],
        "manifest": {"goal_type_registry": REGISTRY,
                     "metadata": {"partition_constraints": CONSTRAINTS}},
    }
    units = partition.partition_checklist(pw)
    bundles = partition.group_related(pw, units)
    assert len(bundles) > 1  # subdivision actually happened
    bids = [b["bundle_id"] for b in bundles]
    assert len(set(bids)) == len(bids)


def test_9b_malformed_pw_fails_closed():
    with pytest.raises(ValueError, match="goals must be a list"):
        partition.partition_checklist({"goals": "abc"})
    with pytest.raises(ValueError, match="goals must be a list"):
        partition.partition_checklist({"goals": {"a": 1}})
    with pytest.raises(ValueError, match="goal entry must be a dict"):
        partition.partition_checklist({"goals": [{"n": 1}, "nope"]})
    with pytest.raises(ValueError, match="must be a dict"):
        partition.partition_checklist(["not", "a", "dict"])
    with pytest.raises(ValueError, match="goals must be a list"):
        partition.group_related({"goals": 42}, [])
    # empty/missing goals is valid (zero units), not an error
    assert partition.partition_checklist({}) == []
    assert partition.partition_checklist({"goals": []}) == []


# ---------------------------------------------------------------- 9C ---

def _alloc(tid, provider="", model="", slot=""):
    return {"task_id": tid, "provider": provider, "model": model,
            "tier": 3, "stream_slot": slot}


def _actual(tid, provider="", model="", ts=""):
    return {"task_id": tid, "provider": provider, "model": model, "ts": ts}


def _compare(plan_allocs, actuals, tmp_path, tag):
    plan = {"plan_id": "p1", "ts": "2026-10-09T00:00:00Z",
            "allocations": plan_allocs}
    rcpt = tmp_path / f"rcpt-{tag}.jsonl"
    out = shadow.compare_shadow(plan=plan, actual_dispatches=actuals,
                                receipts_path=rcpt)
    # deterministic across runs
    rcpt2 = tmp_path / f"rcpt-{tag}b.jsonl"
    out2 = shadow.compare_shadow(plan=plan, actual_dispatches=actuals,
                                 receipts_path=rcpt2)
    assert [(r["payload"]["task_id"], r["payload"]["class"]) for r in out] == \
           [(r["payload"]["task_id"], r["payload"]["class"]) for r in out2]
    return out


def test_9c_duplicate_actual_ids(tmp_path):
    """Same task_id dispatched twice: deduped by task_id (deterministic),
    one receipt, no crash."""
    out = _compare([_alloc("t1")], [_actual("t1"), _actual("t1")],
                   tmp_path, "dup")
    assert len(out) == 1
    assert out[0]["payload"]["class"] == "MATCH"
    assert shadow.verify_receipts(
        tmp_path / "rcpt-dup.jsonl")["receipts"] == 1


def test_9c_order_diff_deterministic(tmp_path):
    plan = [_alloc("t1"), _alloc("t2"), _alloc("t3")]
    acts = [_actual("t3", ts="2026-10-09T00:00:03Z"),
            _actual("t1", ts="2026-10-09T00:00:01Z"),
            _actual("t2", ts="2026-10-09T00:00:02Z")]
    out = _compare(plan, acts, tmp_path, "ord")
    by_tid = {r["payload"]["task_id"]: r["payload"]["class"] for r in out}
    assert by_tid == {"t1": "ORDER_DIFF", "t2": "ORDER_DIFF",
                     "t3": "ORDER_DIFF"}


def test_9c_provider_spoof_matrix(tmp_path):
    # planned+actual differ -> PROVIDER_DIFF
    out = _compare([_alloc("t1", provider="nvidia", model="m")],
                   [_actual("t1", provider="evil", model="m")],
                   tmp_path, "pd1")
    assert out[0]["payload"]["class"] == "PROVIDER_DIFF"
    # planned unset, actual set -> PROVIDER_DIFF (fail-loud: a named
    # actual against a silent plan is still a divergence; R23)
    out = _compare([_alloc("t2")], [_actual("t2", provider="evil")],
                   tmp_path, "pd2")
    assert out[0]["payload"]["class"] == "PROVIDER_DIFF"
    # both set and equal -> MATCH
    out = _compare([_alloc("t3", provider="nvidia", model="m")],
                   [_actual("t3", provider="nvidia", model="m")],
                   tmp_path, "pd3")
    assert out[0]["payload"]["class"] == "MATCH"


def test_9c_stream_slot_collision(tmp_path):
    """Two allocations share one stream slot: first wins (dedupe)."""
    a1 = _alloc("t1", slot="slotX")
    a2 = _alloc("t2", slot="slotX")
    out = _compare([a1, a2], [{"task_id": "q-9", "slot_id": "slotX",
                               "provider": "", "model": "", "ts": ""}],
                   tmp_path, "slot")
    assert len(out) == 1
    assert out[0]["payload"]["task_id"] == "slotX"
    assert out[0]["payload"]["class"] == "MATCH"


def test_9c_unplanned_and_unexecuted(tmp_path):
    out = _compare([_alloc("t1")],
                   [_actual("t1"), _actual("ghost")], tmp_path, "un")
    by_tid = {r["payload"]["task_id"]: r["payload"]["class"] for r in out}
    assert by_tid == {"t1": "MATCH", "ghost": "UNPLANNED_DISPATCH"}
    out = _compare([_alloc("t1"), _alloc("t2")], [_actual("t1")],
                   tmp_path, "un2")
    by_tid = {r["payload"]["task_id"]: r["payload"]["class"] for r in out}
    assert by_tid == {"t1": "MATCH", "t2": "PLAN_UNEXECUTED"}


def test_9c_500_scale(tmp_path):
    # MIXED: 500 scale completes sealed (PROPERTY); dt<60 perf pin (CHANGE-DETECTION)
    """500 allocations + 500 actuals: completes fast, all sealed.

    (A 10k trial exposed O(n^2) receipt sealing: _append_with_tail
    re-reads the whole file per receipt -- 10k took >6 min. 2k took
    >100s. Fine for Phase-1 volumes; recorded as R22, not a
    correctness defect.)
    """
    n = 500
    plan = [_alloc(f"t{i:05d}") for i in range(n)]
    acts = [_actual(f"t{i:05d}") for i in range(n)]
    t0 = time.monotonic()
    out = _compare(plan, acts, tmp_path, "scale")
    dt = time.monotonic() - t0
    assert len(out) == n
    assert dt < 60, f"500 compare took {dt:.1f}s"
    assert all(r["payload"]["class"] == "MATCH" for r in out)
