"""PIPE-010 synthetic dispatch harness tests. 0 provider calls.

Covers: deterministic completion (seeded), virtual quota accounting,
driver-adapter contract, dispatch-fold actuals with provider/ts/slot
metadata, run_synthetic_trial (clean coverage 1.0), failure injection
(ORDER_DIFF / PROVIDER_DIFF / UNPLANNED_DISPATCH / PLAN_UNEXECUTED),
receipt sealing + verification, and the burn.py flag gate (off by
default). Short names: the secret-scrub pre-commit hook flags long
high-entropy identifiers.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import shadow  # noqa: E402
import synthetic_dispatch as syn  # noqa: E402


def _now():
    return datetime(2026, 10, 9, 16, 0, 0, tzinfo=timezone.utc)


def _alloc(i, stream=False):
    if stream:
        return {"task_id": f"syn-salloc-{i}",
                "queue_task_id": "", "stream_slot": f"slot-t{i:02d}",
                "tier": 3, "unit_ref": f"su-{i}",
                "provider": syn.PROVIDER_ID, "model": syn.MODEL,
                "reservation_id": f"rsv-s{i}",
                "governor_receipt_ref": "gov-1",
                "decided_at": "2026-10-09T16:00:00Z"}
    return {"task_id": f"syn-alloc-{i}",
            "queue_task_id": f"t-{i:03d}", "stream_slot": "",
            "tier": 3, "unit_ref": f"u-{i}",
            "provider": syn.PROVIDER_ID, "model": syn.MODEL,
            "reservation_id": f"rsv-{i}",
            "governor_receipt_ref": "gov-1",
            "decided_at": "2026-10-09T16:00:00Z"}


def _plan(n=5, streams=2):
    allocs = [_alloc(i) for i in range(n)]
    allocs += [_alloc(j, stream=True) for j in range(streams)]
    return {"schema": shadow.PLAN_SCHEMA, "plan_id": "shplan-syn-1",
            "window_id": "w-syn", "cycle": 1, "mode": "shadow",
            "ts": "2026-10-09T16:00:00Z", "allocations": allocs,
            "refusals": [], "allocator_crashes": 0}


def _trial(tmp_path, **kw):
    kw.setdefault("plan", _plan())
    kw.setdefault("seed", 7)
    kw.setdefault("receipts_path", tmp_path / "rcpts.jsonl")
    kw.setdefault("now_fn", _now)
    return syn.run_synthetic_trial(**kw)


# --- clean trial ---

def test_clean_trial_coverage_1_0(tmp_path):
    # MIXED: coverage 1.0 (PROPERTY); exact quota dict pin (CHANGE-DETECTION)
    r = _trial(tmp_path)
    assert r["coverage"]["coverage"] == 1.0
    assert r["by_class"] == {shadow.MATCH: 7}
    assert len(r["receipts"]) == 7
    assert r["quota"] == {"limit": 10000, "consumed": 7, "remaining": 9993}
    assert r["quota_exhausted"] == 0
    assert shadow.verify_receipts(
        tmp_path / "rcpts.jsonl") == {"receipts": 7, "verified": True}


def test_clean_trial_actuals_carry_metadata(tmp_path):
    # CHANGE-DETECTION: pins actuals metadata fields; update freely on behavior change; never cite as proof
    r = _trial(tmp_path)
    for a in r["actuals"]:
        assert a["provider"] == syn.PROVIDER_ID
        assert a["model"] == syn.MODEL
        assert a["ts"] >= "2026-10-09T16:00:00Z"  # real timestamps
        assert a["status"] == "completed"


# --- failure injection ---

def test_order_diff_injection_detected(tmp_path):
    r = _trial(tmp_path, inject={"order": "reverse"})
    # Reversal moves every rank except the middle (exp 2 == act 2).
    assert r["by_class"][shadow.ORDER_DIFF] == 4
    assert r["by_class"][shadow.MATCH] == 3  # middle + 2 stream slots
    # Divergence is still covered: a plan existed for every dispatch.
    assert r["coverage"]["coverage"] == 1.0


def test_order_shuffle_injection_detected(tmp_path):
    r = _trial(tmp_path, inject={"order": "shuffle"})
    assert r["by_class"].get(shadow.ORDER_DIFF, 0) >= 1
    assert r["coverage"]["coverage"] == 1.0


def test_provider_diff_injection_detected(tmp_path):
    r = _trial(tmp_path, inject={"provider": "alt"})
    assert r["by_class"][shadow.PROVIDER_DIFF] == 5
    for a in r["actuals"]:
        if a["task_id"].startswith("t-"):
            assert a["provider"] == syn.PROVIDER_ALT


def test_unplanned_and_drop(tmp_path):
    r = _trial(tmp_path, inject={"unplanned": 2, "drop": 1})
    assert r["by_class"][shadow.UNPLANNED_DISPATCH] == 2
    assert r["by_class"][shadow.PLAN_UNEXECUTED] == 1
    cov = r["coverage"]
    assert cov["dispatched_out_of_scope"] == 2
    assert cov["coverage"] == 1.0


# --- determinism ---

def test_determinism_same_seed(tmp_path):
    r1 = _trial(tmp_path, receipts_path=tmp_path / "r1.jsonl")
    r2 = _trial(tmp_path, receipts_path=tmp_path / "r2.jsonl")
    j1 = [json.dumps(a, sort_keys=True) for a in r1["actuals"]]
    j2 = [json.dumps(a, sort_keys=True) for a in r2["actuals"]]
    assert j1 == j2
    s1 = [r["seal"] for r in r1["receipts"]]
    s2 = [r["seal"] for r in r2["receipts"]]
    assert s1 == s2  # identical seals: replay is byte-identical


def test_different_seed_different_order(tmp_path):
    r1 = _trial(tmp_path, receipts_path=tmp_path / "r1.jsonl",
                inject={"order": "shuffle"})
    r2 = _trial(tmp_path, receipts_path=tmp_path / "r2.jsonl", seed=99,
                inject={"order": "shuffle"})
    o1 = [a["task_id"] for a in r1["actuals"]
          if a["task_id"].startswith("t-")]
    o2 = [a["task_id"] for a in r2["actuals"]
          if a["task_id"].startswith("t-")]
    assert o1 != o2  # seeded shuffle actually varies


# --- quota ---

def test_quota_accounting_and_exhaustion(tmp_path):
    r = _trial(tmp_path, quota_limit=3)
    assert r["quota"] == {"limit": 3, "consumed": 3, "remaining": 0}
    assert r["quota_exhausted"] == 4  # 2 backlog + 2 stream undispatched
    assert r["by_class"][shadow.PLAN_UNEXECUTED] == 4
    assert r["by_class"][shadow.MATCH] == 3


def test_virtual_quota_pure_counter():
    q = syn.VirtualQuota(limit=2)
    assert q.acquire("a") and q.acquire("b")
    assert not q.acquire("c")
    assert q.snapshot() == {"limit": 2, "consumed": 2, "remaining": 0}
    with pytest.raises(syn.SyntheticQuotaExceeded):
        q.consume("d")
    with pytest.raises(syn.SyntheticError):
        syn.VirtualQuota(limit=-1)


# --- adapter contract ---

def test_adapter_execute_contract(tmp_path):
    # MIXED: determinism (PROPERTY); exact output-shape + seed-in-text pins (CHANGE-DETECTION)
    ad = syn.SyntheticDispatchAdapter(
        seed=3, usage_log=tmp_path / "usage.jsonl")
    env = {"envelope_id": "e1", "unit_ref": "u-1",
           "prompt_text": "do the thing", "tier": 3}
    out1 = ad.execute(env)
    assert set(out1) == {"artifact_text", "response", "elapsed_seconds"}
    assert out1["response"]["provider"] == syn.PROVIDER_ID
    assert out1["response"]["model"] == syn.MODEL
    assert "seed=3" in out1["artifact_text"]
    # Deterministic: same envelope + seed -> identical output.
    ad2 = syn.SyntheticDispatchAdapter(
        seed=3, usage_log=tmp_path / "u2.jsonl")
    assert ad2.execute(env) == out1
    assert ad.calls == 1 and ad.quota.consumed == 1
    lines = (tmp_path / "usage.jsonl").read_text().splitlines()
    assert len(lines) == 1
    assert json.loads(lines[0])["provider"] == syn.PROVIDER_ID


def test_adapter_execute_fail_closed(tmp_path):
    ad = syn.SyntheticDispatchAdapter(
        seed=1, quota=syn.VirtualQuota(limit=0),
        usage_log=tmp_path / "u.jsonl")
    with pytest.raises(syn.SyntheticQuotaExceeded):
        ad.execute({"envelope_id": "e9", "unit_ref": "u9"})
    with pytest.raises(syn.SyntheticError):
        syn.SyntheticDispatchAdapter().execute("not-a-dict")


def test_complete_spec_fold_record(tmp_path):
    # MIXED: raises on bad input (PROPERTY); exact fold-record field pins (CHANGE-DETECTION)
    ad = syn.SyntheticDispatchAdapter(
        seed=5, usage_log=tmp_path / "u.jsonl")
    spec = {"kind": "audit", "objective": "check x",
            "required_artifact": "report", "round": 3}
    rec = ad.complete_spec(spec, "task-1", "gemini")
    assert rec["event"] == "dispatched"
    assert rec["task_id"] == "task-1"
    assert rec["source"] == syn.PROVIDER_ID
    assert rec["model"] == syn.MODEL
    assert rec["at"]  # wall-clock ts for the live trial
    assert rec["slot_id"] == shadow.slot_id_for("gemini", 3, spec)
    with pytest.raises(syn.SyntheticError):
        ad.complete_spec("bad", "task-2", "gemini")


# -- no network, ever -------------------------------------------------------

def test_zero_network_imports():
    src = Path(syn.__file__).read_text()
    for banned in ("urllib", "socket", "requests", "http.client",
                   "subprocess"):
        assert banned not in src, f"network-adjacent import: {banned}"


# -- burn.py flag gate ---------------------------------------------------------

def test_burn_flag_off_by_default(monkeypatch):
    # MIXED: off by default (PROPERTY); seed 7 / junk->7 pins (CHANGE-DETECTION)
    import burn  # noqa: E402  (heavy import: established pattern)
    monkeypatch.delenv("PIPELINE_SYNTHETIC_DISPATCH", raising=False)
    assert burn._synthetic_on() is False
    assert burn._synthetic_seed() == 7
    monkeypatch.setenv("PIPELINE_SYNTHETIC_DISPATCH", "1")
    assert burn._synthetic_on() is True
    monkeypatch.setenv("PIPELINE_SYNTHETIC_SEED", "42")
    assert burn._synthetic_seed() == 42
    monkeypatch.setenv("PIPELINE_SYNTHETIC_SEED", "junk")
    assert burn._synthetic_seed() == 7  # fail-closed default


def test_fold_row_backwards_compat(tmp_path):
    # CHANGE-DETECTION: pins backward-compat row shape; update freely on behavior change; never cite as proof
    fold = tmp_path / "d.jsonl"
    fold.write_text(
        '{"event":"dispatched","task_id":"t-1","source":"nvidia",'
        '"at":"2026-10-09T12:00:00Z"}\n'
        '{"event":"dispatched","task_id":"t-2","source":"synthetic-dispatch",'
        '"model":"synthetic-1","slot_id":"slot-abc",'
        '"at":"2026-10-09T12:01:00Z"}\n', encoding="utf-8")
    rows, skipped = shadow.actuals_from_dispatch_fold(
        since_ts="", dispatches_path=fold)
    assert skipped == 0
    assert rows[0]["model"] == "" and rows[0]["slot_id"] == ""
    assert rows[1]["model"] == "synthetic-1"
    assert rows[1]["slot_id"] == "slot-abc"
