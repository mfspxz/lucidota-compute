"""PIPE-011 enforced canary tests. 0 provider calls.

Covers: scope parsing, the plan-enforced gate (planned -> executes,
unplanned in-scope -> named refusal + sealed receipt, out-of-scope ->
observe-only, no plan -> fail-closed refusal), the kill drill (halt,
in-flight accounting, sealed kill, measured halt latency),
reconcile() (zero lost / zero double, tamper cases prove the check is
real), and the burn.py hunks (pacer kill check, synthetic gate wiring).
All receipts go to tmp paths (trial-5 hygiene). Short names: the
secret-scrub hook flags long high-entropy identifiers.
"""

from __future__ import annotations

import json
import os
import sys
import threading
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, ".")  # pipeline/ FIRST: a different dispatch.py lives
# at compute/ root (another lane's file) and must not shadow this one.

import dispatch as D  # noqa: E402
import shadow as S  # noqa: E402

SRC = "synthetic-dispatch"


def _slot(i: int) -> str:
    spec = {"round": 7, "kind": "k", "objective": f"obj-{i}",
            "required_artifact": f"ra-{i}"}
    return S.slot_id_for("gemini", 7, spec)


def _plan(slots=(), backlog=()):
    allocs = [{"task_id": f"pa-{i}", "queue_task_id": "",
               "stream_slot": s, "tier": 3} for i, s in enumerate(slots)]
    allocs += [{"task_id": f"pb-{i}", "queue_task_id": t,
                "stream_slot": "", "tier": 3} for i, t in enumerate(backlog)]
    return {"schema": "shadow-plan/1", "plan_id": "shplan-011-t",
            "window_id": "w-011", "cycle": 1, "ts": "2026-10-09T17:00:00Z",
            "allocations": allocs}


def _req(slot="", task="", source=SRC, lane="gemini"):
    return {"task_id": task, "slot_id": slot, "lane": lane,
            "source": source}


def _scoped(monkeypatch):
    monkeypatch.setenv("PIPELINE_MODE", "enforced")
    monkeypatch.setenv("PIPELINE_CANARY_SCOPE", "synthetic:stream")
    monkeypatch.delenv("PIPELINE_KILL", raising=False)


# -- scope --------------------

def test_scope_parse():
    """CHANGE-DETECTION: pins scope grammar"""
    assert D.parse_scope("synthetic:stream")["target"] == "stream"
    assert D.parse_scope("") is None
    assert D.parse_scope("nvidia:all") is None
    assert D.parse_scope("SYNTHETIC:STREAM")["kind"] == "synthetic"


def test_in_scope():
    """MIXED: in-scope decision is a property; exact grammar behavior is a pin"""
    sc = D.parse_scope("synthetic:stream")
    assert D.in_scope(_req(slot="s1"), sc)
    assert not D.in_scope(_req(slot="s1", source="gemini"), sc)
    assert not D.in_scope(_req(task="t1"), sc)  # no slot, not stream
    assert not D.in_scope(_req(slot="s1"), None)


# -- gate --------------------

def test_gate_planned_stream(monkeypatch, tmp_path):
    """MIXED: planned work executing is a property; mode string is a pin"""
    _scoped(monkeypatch)
    d = D.check(_req(slot=_slot(1)), plan=_plan(slots=[_slot(1), _slot(2)]),
                receipts_path=tmp_path / "g.jsonl")
    assert d["allowed"] and d["mode"] == "enforced"


def test_gate_planned_backlog(monkeypatch, tmp_path):
    """MIXED: slotless backlog observing is a property; mode string is a pin"""
    _scoped(monkeypatch)
    d = D.check(_req(task="t-9", source=SRC), plan=_plan(backlog=["t-9"]),
                receipts_path=tmp_path / "g.jsonl")
    # backlog task has no slot_id -> outside the stream scope -> observe
    assert d["allowed"] and d["mode"] == "observe"


def test_gate_unplanned_refused(monkeypatch, tmp_path):
    """MIXED: unplanned dispatch refused with sealed receipt is a property; reason and payload strings are pins"""
    _scoped(monkeypatch)
    rp = tmp_path / "g.jsonl"
    with pytest.raises(D.UnplannedDispatchRefused) as ei:
        D.check(_req(slot="slot-nope"), plan=_plan(slots=[_slot(1)]),
                receipts_path=rp)
    assert ei.value.reason_code == "UNPLANNED_DISPATCH"
    assert ei.value.receipt is not None  # sealed before raise
    v = D.verify_gate_receipts(rp)
    assert v["receipts"] == 1 and v["verified"]
    payload = json.loads(rp.read_text().splitlines()[0])["payload"]
    assert payload["event"] == "REFUSED_UNPLANNED"
    assert payload["key"] == "slot-nope"


def test_gate_out_of_scope_observe(monkeypatch, tmp_path):
    """MIXED: out-of-scope observing and sealing nothing is a property; mode string is a pin"""
    _scoped(monkeypatch)
    rp = tmp_path / "g.jsonl"
    d = D.check(_req(slot="s1", source="gemini"),
                plan=_plan(slots=[_slot(1)]), receipts_path=rp)
    assert d["allowed"] and d["mode"] == "observe"
    assert not rp.exists()  # observe-only seals nothing


def test_gate_no_scope_no_enforce(monkeypatch, tmp_path):
    """CHANGE-DETECTION: pins no-scope gate inertness"""
    monkeypatch.setenv("PIPELINE_MODE", "enforced")
    monkeypatch.delenv("PIPELINE_CANARY_SCOPE", raising=False)
    rp = tmp_path / "g.jsonl"
    d = D.check(_req(slot="whatever"), plan=None, receipts_path=rp)
    assert d["allowed"] and d["mode"] == "observe"
    assert not rp.exists()


def test_gate_no_plan_fail_closed(monkeypatch, tmp_path):
    """MIXED: no plan failing closed is a property; payload event string is a pin"""
    _scoped(monkeypatch)
    rp = tmp_path / "g.jsonl"
    with pytest.raises(D.NoPlanRefused) as ei:
        D.check(_req(slot=_slot(1)), plan=None,
                plans_path=tmp_path / "no-plans.jsonl", receipts_path=rp)
    assert ei.value.reason_code == "NO_PLAN"
    payload = json.loads(rp.read_text().splitlines()[0])["payload"]
    assert payload["event"] == "REFUSED_NO_PLAN"


def test_gate_malformed(monkeypatch, tmp_path):
    """PROPERTY: malformed requests error"""
    _scoped(monkeypatch)
    with pytest.raises(D.DispatchError):
        D.check({"lane": "gemini"}, plan=_plan(),
                receipts_path=tmp_path / "g.jsonl")
    with pytest.raises(D.DispatchError):
        D.check("nope", plan=_plan(), receipts_path=tmp_path / "g.jsonl")


# -- kill drill --------------------

def _drill(monkeypatch, tmp_path, **kw):
    _scoped(monkeypatch)
    slots = [_slot(i) for i in (1, 2, 3, 4)]
    plan = _plan(slots=slots)
    reqs = [
        _req(slot=slots[0]),
        _req(task="ext-1", source="gemini"),   # out of scope -> observe
        _req(slot="slot-unplanned"),            # in scope, unplanned
        _req(slot=slots[1]),
        _req(slot=slots[2]),                    # slow: kill lands mid-flight
    ]
    kw.setdefault("kill_after_started", 4)
    kw.setdefault("slow_keys", (slots[2],))
    return D.run_kill_drill(plan=plan, requests=reqs,
                            receipts_path=tmp_path / "g.jsonl", **kw)


def test_kill_drill(monkeypatch, tmp_path):
    """MIXED: kill invariants (no start after kill, in-flight aborted) are properties; exact terminals, latency, and counts are pins"""
    out = _drill(monkeypatch, tmp_path)
    by_key = {r["key"]: r["terminal"] for r in out["fold"]}
    s = [_slot(i) for i in (1, 2, 3)]
    assert by_key[s[0]] == "completed"
    assert by_key["ext-1"] == "completed"          # observe dispatches
    assert by_key["slot-unplanned"] == "refused_unplanned"
    assert by_key[s[1]] == "completed"
    assert by_key[s[2]] == "aborted_by_kill"      # in flight at kill
    assert out["started_after_kill"] == 0         # halt is prompt
    assert 0 <= out["halt_latency_s"] < 5         # measured, sane
    assert out["kill_iso"]
    v = D.verify_gate_receipts(out["receipts_path"])
    assert v["receipts"] == 2 and v["verified"]   # REFUSED + KILL
    # env hygiene: the drill restores what it touched
    assert "PIPELINE_KILL" not in os.environ


def test_kill_drill_reconcile_ok(monkeypatch, tmp_path):
    """MIXED: zero lost and zero double is a property; exact counts and schema strings are pins"""
    out = _drill(monkeypatch, tmp_path)
    slots = [_slot(i) for i in (1, 2, 3, 4)]
    r = D.reconcile(fold=out["fold"], plan=_plan(slots=slots),
                    receipts_path=out["receipts_path"],
                    out_path=tmp_path / "r.jsonl")
    assert r["ok"] is True
    assert r["lost"] == [] and r["double_counted"] == [] \
        and r["unenforced"] == []
    assert r["counts"]["completed"] == 3
    art = r["artifact"]
    assert art["payload"]["schema"] == "dispatch-reconcile/1"
    assert art["payload"]["ok"] is True
    assert art["status"] == "established"


def test_reconcile_lost(monkeypatch, tmp_path):
    """PROPERTY: zombie detected; proves the reconcile check is real"""
    out = _drill(monkeypatch, tmp_path)
    fold = [dict(r) for r in out["fold"]]
    for r in fold:
        if r["terminal"] == "completed":
            r["terminal"] = "started"  # zombie
            break
    r = D.reconcile(fold=fold, plan=_plan(slots=[_slot(i)
                                                 for i in (1, 2, 3, 4)]),
                    out_path=tmp_path / "r.jsonl")
    assert r["ok"] is False and len(r["lost"]) == 1


def test_reconcile_double(monkeypatch, tmp_path):
    """PROPERTY: double-count detected; proves the check is real"""
    out = _drill(monkeypatch, tmp_path)
    fold = [dict(r) for r in out["fold"]]
    dup = next(r for r in fold if r["terminal"] == "completed")
    fold.append(dict(dup))  # same key completed twice
    r = D.reconcile(fold=fold, out_path=tmp_path / "r.jsonl")
    assert r["ok"] is False and len(r["double_counted"]) == 1


def test_reconcile_unenforced(monkeypatch, tmp_path):
    """PROPERTY: unenforced completion detected; proves the check is real"""
    out = _drill(monkeypatch, tmp_path)
    fold = [dict(r) for r in out["fold"]]
    fold.append({"key": "ghost-slot", "slot_id": "ghost-slot",
                 "mode": "enforced", "terminal": "completed"})
    slots = [_slot(i) for i in (1, 2, 3, 4)]
    r = D.reconcile(fold=fold, plan=_plan(slots=slots),
                    out_path=tmp_path / "r.jsonl")
    assert r["ok"] is False and r["unenforced"] == ["ghost-slot"]


# -- burn.py hunks --------------------

def test_pacer_kill_halts(monkeypatch):
    """PROPERTY: kill signal stops all dispatch"""
    import burn
    monkeypatch.setenv("PIPELINE_KILL", "1")
    burn._stop.clear()
    calls = []
    t = threading.Thread(target=burn._pacer,
                         args=("t-kill", 0.01, calls.append,
                               "gemini", None, None),
                         daemon=True)
    t.start()
    t.join(timeout=10)
    assert not t.is_alive()
    assert calls == []  # no dispatch after the kill signal
    monkeypatch.delenv("PIPELINE_KILL", raising=False)


def _stub_burn(monkeypatch):
    import burn
    added, marked, folded = [], [], []

    class _FakeAd:
        def __init__(self, **kw):
            pass

        def complete_spec(self, spec, task_id, lane):
            return {"event": "dispatched", "task_id": task_id,
                    "source": "synthetic-dispatch", "at": "t",
                    "slot_id": "s", "lane": lane}

    monkeypatch.setattr(burn, "_queue_add",
                        lambda spec: added.append(spec) or
                        {"task_id": "q-1"})
    monkeypatch.setattr(burn, "_queue_mark",
                        lambda tid, st, dh="": marked.append((tid, st)))
    monkeypatch.setattr(burn, "_append_dispatch_fold", folded.append)
    monkeypatch.setattr(burn._p_synth, "SyntheticDispatchAdapter", _FakeAd)
    return added, marked, folded


def _spec(i=1):
    return {"round": 7, "kind": "k", "objective": f"obj-{i}",
            "required_artifact": f"ra-{i}", "purpose": "p", "value": 1,
            "priority": 1, "classification": "c", "task_class": "t",
            "input_size": 1}


def test_synth_gate_refused(monkeypatch, tmp_path):
    """PROPERTY: unplanned synthetic dispatch refused before queue"""
    import burn
    import pipeline.shadow as sh
    _scoped(monkeypatch)
    added, _marked, _folded = _stub_burn(monkeypatch)
    plans = tmp_path / "plans.jsonl"
    plan = _plan(slots=[_slot(9)])  # our spec's slot NOT planned
    plans.write_text(json.dumps(plan) + "\n")
    monkeypatch.setattr(sh, "PLANS_PATH", plans)
    before = dict(burn._counts)
    burn.dispatch_synthetic(_spec(1))
    assert added == []  # refused before queue_add
    assert burn._counts.get("synthetic_refused", 0) > \
        before.get("synthetic_refused", 0)


def test_synth_gate_allowed(monkeypatch, tmp_path):
    """MIXED: planned dispatch proceeding is a property; exact mark tuple is a pin"""
    import burn
    import pipeline.shadow as sh
    _scoped(monkeypatch)
    added, marked, folded = _stub_burn(monkeypatch)
    plans = tmp_path / "plans.jsonl"
    plan = _plan(slots=[_slot(1)])  # spec(1) slot IS planned
    plans.write_text(json.dumps(plan) + "\n")
    monkeypatch.setattr(sh, "PLANS_PATH", plans)
    burn.dispatch_synthetic(_spec(1))
    assert len(added) == 1
    assert marked == [("q-1", "completed")]
    assert len(folded) == 1


def test_synth_gate_inert_no_scope(monkeypatch, tmp_path):
    """CHANGE-DETECTION: pins no-scope gate inertness"""
    import burn
    monkeypatch.setenv("PIPELINE_MODE", "enforced")
    monkeypatch.delenv("PIPELINE_CANARY_SCOPE", raising=False)
    added, _marked, _folded = _stub_burn(monkeypatch)
    burn.dispatch_synthetic(_spec(1))
    assert len(added) == 1  # no scope -> gate observe -> proceeds
