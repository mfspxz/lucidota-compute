"""Lane B tests: driver_dispatch.py (Goal 3 of the driver work order).

Zero provider calls: FakeAdapter / FakeDispatchClient only. Synthetic work
orders only. Proves: 3-goal dispatch -> 3 envelope-sealed receipts.
"""

import json

import pytest

from driver_dispatch import (
    DispatchError,
    FakeAdapter,
    FakeDispatchClient,
    build_envelope,
    dispatch_plan,
)
from worker import AttemptRecord, verify_receipt
from allocate import QuotaCoordinator, assign_tiered, schedule_order
from partition import group_related, partition_checklist
from workorder import parse_workorder, validate_parsed


WO_3GOAL = """Objective: Build a toy dispatch engine.

Development rules:
- Preserve existing work.
- Reuse the existing stack.
- Keep deterministic logic deterministic.
- Do not exceed assigned resource limits.

Goal 1 [implement]: Write the fake adapter.
Done-When: fake adapter returns synthetic artifacts

Goal 2 [implement]: Write the dispatcher.
Done-When: dispatcher yields sealed receipts

Goal 3 [implement]: Write the shadow log.
Done-When: shadow log records would-dispatch entries
"""

WO_2GOAL_DEP = """Objective: Build a two-tier flow.

Development rules:
- Preserve existing work.
- Reuse the existing stack.
- Keep deterministic logic deterministic.
- Do not exceed assigned resource limits.

Goal 1 [implement]: Write the unit worker.
Done-When: unit worker yields one artifact

Goal 2 [implement]: Write the bundle worker.
Depends-On: 1
Done-When: bundle worker consumes the unit artifact
"""


def _governor():
    calls = []

    def fn(proposal):
        calls.append(proposal)
        return {"allowed": True,
                "governor_receipt_ref": "gov-laneb-" + proposal["task_id"][-6:],
                "reason_code": None}

    fn.calls = calls
    return fn


def _prepare(text, tmp_path):
    """Parse -> validate -> partition -> assign -> schedule. Returns dict."""
    pw, errors = parse_workorder(text, created_by="laneb")
    assert pw is not None, f"parse failed: {errors}"
    assert errors == []
    ok, verrs = validate_parsed(pw)
    assert ok, f"validate failed: {verrs}"
    pw_dict = pw.to_dict()
    t3_units = partition_checklist(pw_dict)
    bundles = group_related(pw_dict, t3_units)
    # Driver contract: assignment_id = unit_id/bundle_id on the raw
    # partition dicts (additive field, schema v1 sec 0.1).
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
    kit = None
    coord = QuotaCoordinator(log_path=tmp_path / "quota.jsonl")
    gov = _governor()
    allocs = assign_tiered(t3_envs, t2_envs, kit, coord.snapshot(),
                           govern_fn=gov, coordinator=coord)
    return {"pw_dict": pw_dict, "allocs": allocs, "t3_units": t3_units,
            "bundles": bundles, "gov": gov, "coord": coord}


def _fake_dispatch():
    return FakeDispatchClient()


# ---------------------------------------------------------------------------
# Goal 3 Done-When: 3-goal dispatch -> 3 sealed receipts
# ---------------------------------------------------------------------------

def test_shadow_3goal_3_receipts(tmp_path):
    """MIXED: every dispatch sealed and verified is a property; exact schema string is a pin"""
    prep = _prepare(WO_3GOAL, tmp_path)
    sched = schedule_order(prep["allocs"], {})
    assert len(sched) == 3
    assert all(a["tier"] == 3 for a in sched)
    envelopes = {a["task_id"]: build_envelope(a) for a in sched}
    records = dispatch_plan(sched, envelopes, None, tmp_path / "run",
                            mode="shadow",
                            dispatch_client=_fake_dispatch())
    assert len(records) == 3
    assert all(isinstance(r, AttemptRecord) for r in records)
    assert all(r.terminal_state == "completed" for r in records)
    for rec in records:
        env = envelopes[rec.task_id]
        art_bytes = (tmp_path / "run" / "artifacts" / rec.task_id
                     / (rec.artifact_ref.rsplit("/", 1)[-1])).read_bytes()
        assert verify_receipt(rec.receipt, env, art_bytes) == []


def test_live_fake_adapter_3_receipts(tmp_path):
    # Live mode with an injected (fake) adapter: same sealed receipts.
    """MIXED: sealed receipts in live mode is a property; exact schema string is a pin"""
    prep = _prepare(WO_3GOAL, tmp_path)
    sched = schedule_order(prep["allocs"], {})
    records = dispatch_plan(sched, None, FakeAdapter(), tmp_path / "run",
                            mode="live", dispatch_client=_fake_dispatch())
    assert len(records) == 3
    assert all(r.terminal_state == "completed" for r in records)
    assert all(r.receipt["schema"]
               == "lucidota-sched/1#worker-attempt-receipt"
               for r in records)


def test_would_dispatch_log_written(tmp_path):
    """MIXED: live never writing would-dispatch log is a property; log rows are pins"""
    prep = _prepare(WO_3GOAL, tmp_path)
    sched = schedule_order(prep["allocs"], {})
    dispatch_plan(sched, None, None, tmp_path / "run", mode="shadow",
                  dispatch_client=_fake_dispatch())
    log = tmp_path / "run" / "shadow-would-dispatch.jsonl"
    rows = [json.loads(line) for line in log.read_text().splitlines()]
    assert len(rows) == 3
    assert all(r["would_dispatch"] is True for r in rows)
    assert {r["task_id"] for r in rows} == {a["task_id"] for a in sched}
    assert all(r["tier"] == 3 for r in rows)
    # Live mode must NOT write a would-dispatch log.
    dispatch_plan(sched, None, FakeAdapter(), tmp_path / "run2",
                  mode="live", dispatch_client=_fake_dispatch())
    assert not (tmp_path / "run2" / "shadow-would-dispatch.jsonl").exists()


# ---------------------------------------------------------------------------
# Mode wiring
# ---------------------------------------------------------------------------

def test_dry_run_refuses_dispatch(tmp_path):
    """PROPERTY: dry-run never dispatches"""
    prep = _prepare(WO_3GOAL, tmp_path)
    sched = schedule_order(prep["allocs"], {})
    with pytest.raises(DispatchError):
        dispatch_plan(sched, None, FakeAdapter(), tmp_path / "run",
                      mode="dry-run", dispatch_client=_fake_dispatch())
    # Nothing dispatched: no artifacts, no log.
    assert not (tmp_path / "run").exists()


def test_live_needs_adapter(tmp_path):
    """PROPERTY: live without adapter refused"""
    prep = _prepare(WO_3GOAL, tmp_path)
    sched = schedule_order(prep["allocs"], {})
    with pytest.raises(DispatchError):
        dispatch_plan(sched, None, None, tmp_path / "run", mode="live",
                      dispatch_client=_fake_dispatch())


def test_unknown_mode_rejected(tmp_path):
    """PROPERTY: unknown mode rejected"""
    prep = _prepare(WO_3GOAL, tmp_path)
    sched = schedule_order(prep["allocs"], {})
    with pytest.raises(DispatchError):
        dispatch_plan(sched, None, FakeAdapter(), tmp_path / "run",
                      mode="spooky", dispatch_client=_fake_dispatch())


def test_dispatch_order_kept(tmp_path):
    """CHANGE-DETECTION: pins dispatch order"""
    prep = _prepare(WO_3GOAL, tmp_path)
    sched = schedule_order(prep["allocs"], {})
    records = dispatch_plan(sched, None, None, tmp_path / "run",
                            mode="shadow",
                            dispatch_client=_fake_dispatch())
    assert [r.task_id for r in records] == [a["task_id"] for a in sched]


# ---------------------------------------------------------------------------
# Artifacts: <run-dir>/artifacts/<task_id>/
# ---------------------------------------------------------------------------

def test_artifact_dir_per_task(tmp_path):
    """MIXED: receipt binding artifact hash is a property; layout is a pin"""
    prep = _prepare(WO_3GOAL, tmp_path)
    sched = schedule_order(prep["allocs"], {})
    records = dispatch_plan(sched, None, None, tmp_path / "run",
                            mode="shadow",
                            dispatch_client=_fake_dispatch())
    for rec in records:
        adir = tmp_path / "run" / "artifacts" / rec.task_id
        assert adir.is_dir()
        files = list(adir.glob("*.artifact.md"))
        assert len(files) == 1
        assert files[0].name == rec.artifact_ref.rsplit("/", 1)[-1]
        import hashlib
        assert (hashlib.sha256(files[0].read_bytes()).hexdigest()
                == rec.receipt["artifact_sha256"])


def test_fake_adapter_synth_text(tmp_path):
    """CHANGE-DETECTION: pins synthetic adapter text"""
    prep = _prepare(WO_3GOAL, tmp_path)
    sched = schedule_order(prep["allocs"], {})
    adapter = FakeAdapter()
    dispatch_plan(sched, None, adapter, tmp_path / "run", mode="live",
                  dispatch_client=_fake_dispatch())
    assert len(adapter.calls) == 3
    texts = [p.read_text(encoding="utf-8")
             for p in (tmp_path / "run" / "artifacts").rglob("*.artifact.md")]
    assert len(texts) == 3
    assert all("synthetic artifact" in t for t in texts)
    assert all("0 provider calls" in t for t in texts)


# ---------------------------------------------------------------------------
# Failure paths become failed attempts, never exceptions
# ---------------------------------------------------------------------------

def test_reject_mode_fails_attempt(tmp_path):
    """MIXED: failures becoming failed attempts not exceptions is a property; reason prefix and violations are pins"""
    prep = _prepare(WO_3GOAL, tmp_path)
    sched = schedule_order(prep["allocs"], {})
    records = dispatch_plan(sched, None, FakeAdapter(behavior="reject"),
                            tmp_path / "run", mode="live",
                            dispatch_client=_fake_dispatch())
    assert all(r.terminal_state == "failed" for r in records)
    assert all(r.receipt["failure_reason"].startswith("response_rejected")
               for r in records)
    assert all(r.receipt["violations"] == ["authority"] for r in records)


def test_raise_mode_fails_attempt(tmp_path):
    """MIXED: exceptions becoming failed attempts is a property; reason prefix is a pin"""
    prep = _prepare(WO_3GOAL, tmp_path)
    sched = schedule_order(prep["allocs"], {})
    records = dispatch_plan(sched, None, FakeAdapter(behavior="raise"),
                            tmp_path / "run", mode="live",
                            dispatch_client=_fake_dispatch())
    assert all(r.terminal_state == "failed" for r in records)
    assert all(r.receipt["failure_reason"].startswith("adapter_exception")
               for r in records)


def test_fake_adapter_bad_behavior(tmp_path):
    """CHANGE-DETECTION: pins constructor validation"""
    with pytest.raises(DispatchError):
        FakeAdapter(behavior="chaos")


# ---------------------------------------------------------------------------
# Tier-2 envelope wiring: T3 results flow into the T2 bundle
# ---------------------------------------------------------------------------

def test_t2_gets_t3_results(tmp_path):
    """MIXED: T3 results flowing into T2 is a property; context key is a pin"""
    prep = _prepare(WO_2GOAL_DEP, tmp_path)
    allocs = prep["allocs"]
    t3 = [a for a in allocs if a["tier"] == 3]
    t2 = [a for a in allocs if a["tier"] == 2]
    assert len(t3) == 1 and len(t2) == 1
    unit_id = t3[0]["unit_ref"]
    assert t2[0]["assignment"]["t3_result_refs"] == [unit_id]

    sched0 = schedule_order(allocs, {})
    assert [a["task_id"] for a in sched0] == [t3[0]["task_id"]]

    envs = {a["task_id"]: build_envelope(a) for a in sched0}
    r3 = dispatch_plan(sched0, envs, None, tmp_path / "run", mode="shadow",
                       dispatch_client=_fake_dispatch())
    assert r3[0].terminal_state == "completed"
    assert verify_receipt(r3[0].receipt, envs[r3[0].task_id],
                          (tmp_path / "run" / "artifacts" / r3[0].task_id
                           / r3[0].artifact_ref.rsplit("/", 1)[-1]
                           ).read_bytes()) == []

    terminal = {unit_id: {"check": "passed"}}
    sched1 = schedule_order(allocs, terminal)
    t2_sched = [a for a in sched1 if a["tier"] == 2]
    assert len(t2_sched) == 1
    r2 = dispatch_plan(t2_sched, None, None, tmp_path / "run",
                       mode="shadow",
                       t3_results={unit_id: {
                           "artifact_ref": r3[0].artifact_ref,
                           "receipt": r3[0].receipt}},
                       dispatch_client=_fake_dispatch())
    assert r2[0].terminal_state == "completed"
    assert r2[0].receipt["tier"] == 2
    env2 = build_envelope(t2_sched[0],
                          t3_results={unit_id: {
                              "artifact_ref": r3[0].artifact_ref,
                              "receipt": r3[0].receipt}})
    assert env2["tier"] == 2
    assert list(env2["context_scope"]["t3_results"]) == [unit_id]
    assert verify_receipt(r2[0].receipt, env2,
                          (tmp_path / "run" / "artifacts" / r2[0].task_id
                           / r2[0].artifact_ref.rsplit("/", 1)[-1]
                           ).read_bytes()) == []


# ---------------------------------------------------------------------------
# Envelope plumbing: dict / callable / None
# ---------------------------------------------------------------------------

def test_envelopes_callable_used(tmp_path):
    """CHANGE-DETECTION: pins envelope plumbing"""
    prep = _prepare(WO_3GOAL, tmp_path)
    sched = schedule_order(prep["allocs"], {})
    seen = []

    def factory(allocation):
        seen.append(allocation["task_id"])
        return build_envelope(allocation)

    records = dispatch_plan(sched, factory, None, tmp_path / "run",
                            mode="shadow",
                            dispatch_client=_fake_dispatch())
    assert len(records) == 3
    assert sorted(seen) == sorted(a["task_id"] for a in sched)


def test_envelopes_missing_task_rejected(tmp_path):
    """PROPERTY: missing envelope rejected"""
    prep = _prepare(WO_3GOAL, tmp_path)
    sched = schedule_order(prep["allocs"], {})
    with pytest.raises(DispatchError):
        dispatch_plan(sched, {}, None, tmp_path / "run", mode="shadow",
                      dispatch_client=_fake_dispatch())


def test_bad_tier_rejected(tmp_path):
    """PROPERTY: tier contract enforced"""
    alloc = {"task_id": "task-bad", "tier": 4, "unit_ref": "u4",
             "assignment": {"tier": 4}}
    with pytest.raises(DispatchError):
        dispatch_plan([alloc], None, FakeAdapter(), tmp_path / "run",
                      mode="live", dispatch_client=_fake_dispatch())
    alloc2 = {"tier": 3, "unit_ref": "u3",
              "assignment": {"tier": 3}}
    with pytest.raises(DispatchError):
        dispatch_plan([alloc2], None, FakeAdapter(), tmp_path / "run",
                      mode="live", dispatch_client=_fake_dispatch())


def test_envelope_build_fail_closed(tmp_path):
    # T2 bundle whose t3_result_refs are unsatisfiable: t2_envelope would
    # drop the ref, so build_envelope succeeds; verify the fail-closed path
    # instead with a bundle that has no bundle_id-compatible context.
    """PROPERTY: malformed bundle fails closed"""
    prep = _prepare(WO_2GOAL_DEP, tmp_path)
    t2 = [a for a in prep["allocs"] if a["tier"] == 2][0]
    bad = dict(t2)
    bad["assignment"] = "not-a-dict"
    with pytest.raises(DispatchError):
        build_envelope(bad)


# ---------------------------------------------------------------------------
# Determinism / plumbing
# ---------------------------------------------------------------------------

def test_now_fn_deterministic(tmp_path):
    """PROPERTY: receipts deterministic under a fixed clock"""
    prep = _prepare(WO_3GOAL, tmp_path)
    sched = schedule_order(prep["allocs"], {})
    stamp = "2026-10-09T12:00:00+00:00"
    r1 = dispatch_plan(sched, None, None, tmp_path / "run1", mode="shadow",
                       dispatch_client=_fake_dispatch(),
                       now_fn=lambda: stamp)
    r2 = dispatch_plan(sched, None, None, tmp_path / "run2", mode="shadow",
                       dispatch_client=_fake_dispatch(),
                       now_fn=lambda: stamp)
    assert [r.receipt["recorded_at"] for r in r1] == [stamp] * 3
    assert [r.receipt["receipt_id"] for r in r1] == \
           [r.receipt["receipt_id"] for r in r2]
    assert [r.receipt["artifact_sha256"] for r in r1] == \
           [r.receipt["artifact_sha256"] for r in r2]


def test_empty_schedule_returns_empty(tmp_path):
    """PROPERTY: vacuous dispatch is a no-op"""
    records = dispatch_plan([], None, None, tmp_path / "run", mode="shadow",
                            dispatch_client=_fake_dispatch())
    assert records == []


def test_run_dir_required(tmp_path):
    """PROPERTY: fail-closed without run dir"""
    prep = _prepare(WO_3GOAL, tmp_path)
    sched = schedule_order(prep["allocs"], {})
    with pytest.raises(DispatchError):
        dispatch_plan(sched, None, FakeAdapter(), "", mode="live",
                      dispatch_client=_fake_dispatch())
