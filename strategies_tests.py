"""
Strategies test suite — RT-C6 (war_room is real) and RT-C8 (cross_check compares).

All adapter calls are stubbed: ZERO NVIDIA calls. We test the strategy
machinery — panel dispatch, comparison, verdicts, determinism — not models.
Run: python3 strategies_tests.py
"""
from __future__ import annotations

import json
import hashlib
import sys
import tempfile
import time
from pathlib import Path
from types import SimpleNamespace

CDIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CDIR))
from contracts import Capability, Execution, RoutingDecision, TaskFeatures

import router

PASS, FAIL = "PASS", "FAIL"
results = []


def check(name, cond, detail=""):
    results.append((PASS if cond else FAIL, name, detail))
    print(f"[{PASS if cond else FAIL}] {name} — {detail if not cond else str(detail)[:60]}")


RAW = CDIR / "raw"
RAW.mkdir(exist_ok=True)
_counter = [0]


def make_ex(source_id, text=None, status="success"):
    """Stub execution with persisted raw output, like the real adapters.
    Carries identity (RT-2026-10-08-IDENT-1) so fixtures stay gate-compliant."""
    _counter[0] += 1
    rh = hashlib.sha256(
        f"strategies-test\x00{source_id}\x00{_counter[0]}".encode()).hexdigest()
    ex = Execution(source_id=source_id, status=status, request_hash=rh,
                   input_ref=f"test-prompt-sha256:{rh}")
    if text is not None and status == "success":
        p = RAW / f"test-{_counter[0]}.txt"
        p.write_text(text)
        ex.raw_output_ref = str(p)
    return ex


NV = "nvidia/nvidia-nim-hosted@hosted-2026-10-07"
AR = "ai-router/ai-router-free@worker-2026-10-07"

TASK = TaskFeatures(task_class="reasoning", input_size=60000,
                    extra={"purpose": "t", "value": 0.9})


def war_decision():
    return RoutingDecision(task_features=TASK, feasible_sources=[NV, AR],
                           infeasible={}, chosen_source=NV,
                           strategy="war_room", reason="test")


def cc_decision():
    return RoutingDecision(task_features=TASK, feasible_sources=[NV, AR],
                           infeasible={}, chosen_source=NV,
                           strategy="cross_check", reason="test")


# ---- stubbing helpers ----
_saved = {}


def stub(name, fn):
    _saved[name] = getattr(router, name)
    setattr(router, name, fn)


def unstub_all():
    for name, fn in _saved.items():
        setattr(router, name, fn)
    _saved.clear()


def fake_source():
    return SimpleNamespace(identity=SimpleNamespace(provider_id="nvidia"))


# ---------------------------------------------------------------- hermetic registry
# The burn lane rewrites the real registry.json concurrently (ai-router flip
# on Cloudflare state). Any real read is a race: torn JSON -> CorruptInput,
# or a missing ai-router key -> KeyError (the 2026-10-08 verifier failure).
# The whole suite therefore runs against a stubbed registry for the entire
# process. Sections needing their own registry shape re-stub via
# stub("reg", ...), which saves/restores against this baseline. Zero real
# registry reads, zero real registry.json file touches in this process.
router.reg = SimpleNamespace(
    load=lambda: {NV: fake_source(), AR: fake_source()})


# =====================================================================
# 1. war_room AGREE
stub("_nvidia_models_for", lambda task, src: ["m/b", "m/a"])
stub("_model_effective_quality",
     lambda mid, task: {"m/a": 0.9, "m/b": 0.8}[mid])
stub("_dispatch_nvidia_model",
     lambda model, prompt, payload, task: make_ex(NV, text="SAME ANSWER"))
try:
    r = router.execute_war_room(war_decision(), TASK, "prompt", {})
    check("WR-1 agree", r["verdict"] == "AGREE" and not r["contested"]
          and r["output_text"] == "SAME ANSWER"
          and len(r["panels"]) == 2 and len(r["executions"]) == 2,
          f"verdict={r['verdict']} panels={len(r['panels'])}")
    # Deterministic panel order: follows _nvidia_models_for order
    # (real impl: quality desc, model_id ASC). Stub returns [m/b, m/a].
    check("WR-2 panel order deterministic",
          [p["model"] for p in r["panels"]] == ["m/b", "m/a"],
          str([p["model"] for p in r["panels"]]))
finally:
    unstub_all()

# =====================================================================
# 2. war_room DISAGREE -> higher quality wins, contested
stub("_nvidia_models_for", lambda task, src: ["m/b", "m/a"])
stub("_model_effective_quality",
     lambda mid, task: {"m/a": 0.9, "m/b": 0.4}[mid])
texts = {"m/a": "ANSWER A", "m/b": "ANSWER B"}
stub("_dispatch_nvidia_model",
     lambda model, prompt, payload, task: make_ex(NV, text=texts[model]))
stub("reg", SimpleNamespace(load=lambda: {NV: fake_source()}))
# NOTE: router.reg is the registry module; patch its load via router namespace
try:
    r = router.execute_war_room(war_decision(), TASK, "prompt", {})
    check("WR-3 disagree contested, best wins",
          r["verdict"] == "DISAGREE" and r["contested"]
          and r["output_text"] == "ANSWER A"
          and "first_diff_line" in r["diff_summary"],
          f"verdict={r['verdict']} out={r['output_text']!r}")
finally:
    unstub_all()

# =====================================================================
# 3. war_room second panel via ai-router when only 1 nvidia model
stub("_nvidia_models_for", lambda task, src: ["m/a"])
stub("_model_effective_quality", lambda mid, task: 0.9)
stub("_dispatch_nvidia_model",
     lambda model, prompt, payload, task: make_ex(NV, text="X"))
stub("_dispatch",
     lambda decision, task, prompt, payload: make_ex(AR, text="X"))
try:
    r = router.execute_war_room(war_decision(), TASK, "prompt", {})
    check("WR-4 ai-router second panel",
          len(r["panels"]) == 2 and r["panels"][1]["kind"] == "ai-router"
          and r["verdict"] == "AGREE",
          str([(p["kind"], p["model"][:20]) for p in r["panels"]]))
finally:
    unstub_all()

# =====================================================================
# 4. war_room SOLO when no second panel available
stub("_nvidia_models_for", lambda task, src: ["m/a"])
stub("_model_effective_quality", lambda mid, task: 0.9)
stub("_dispatch_nvidia_model",
     lambda model, prompt, payload, task: make_ex(NV, text="SOLO OUT"))
try:
    d = RoutingDecision(task_features=TASK, feasible_sources=[NV],
                        infeasible={}, chosen_source=NV,
                        strategy="war_room", reason="test")
    r = router.execute_war_room(d, TASK, "prompt", {})
    check("WR-5 solo degraded honestly",
          r["verdict"] == "SOLO" and r["output_text"] == "SOLO OUT"
          and not r["contested"],
          r["verdict"])
finally:
    unstub_all()

# =====================================================================
# 5. war_room ALL_FAILED
stub("_nvidia_models_for", lambda task, src: ["m/a", "m/b"])
stub("_model_effective_quality", lambda mid, task: 0.5)
stub("_dispatch_nvidia_model",
     lambda model, prompt, payload, task: make_ex(NV, status="error"))
try:
    r = router.execute_war_room(war_decision(), TASK, "prompt", {})
    check("WR-6 all failed",
          r["verdict"] == "ALL_FAILED" and r["output_text"] == ""
          and r["execution"].status == "error",
          r["verdict"])
finally:
    unstub_all()

# =====================================================================
# 6. cross_check AGREE
stub("_nvidia_models_for", lambda task, src: ["m/a"])
stub("_dispatch_nvidia_model",
     lambda model, prompt, payload, task: make_ex(NV, text="CC SAME"))
stub("_dispatch",
     lambda decision, task, prompt, payload: make_ex(AR, text="CC SAME"))
stub("_rank_key", lambda *a: (0,))
try:
    r = router.execute_cross_check(cc_decision(), TASK, "prompt", {},
                                   {"utilization": 0.1}, router.POLICY)
    check("CC-1 agree",
          r["verdict"] == "AGREE" and not r["contested"]
          and r["secondary"]["status"] == "success"
          and len(r["executions"]) == 2,
          r["verdict"])
finally:
    unstub_all()

# =====================================================================
# 7. cross_check DISAGREE
stub("_nvidia_models_for", lambda task, src: ["m/a"])
stub("_dispatch_nvidia_model",
     lambda model, prompt, payload, task: make_ex(NV, text="line1\nline2A"))
stub("_dispatch",
     lambda decision, task, prompt, payload: make_ex(AR, text="line1\nline2B"))
stub("_rank_key", lambda *a: (0,))
try:
    r = router.execute_cross_check(cc_decision(), TASK, "prompt", {},
                                   {"utilization": 0.1}, router.POLICY)
    check("CC-2 disagree",
          r["verdict"] == "DISAGREE" and r["contested"]
          and "first_diff_line=1" in r["diff_summary"],
          r["diff_summary"].split("\n")[0])
finally:
    unstub_all()

# =====================================================================
# 8. cross_check NO_SECONDARY
stub("_nvidia_models_for", lambda task, src: ["m/a"])
stub("_dispatch_nvidia_model",
     lambda model, prompt, payload, task: make_ex(NV, text="ONLY"))
try:
    d = RoutingDecision(task_features=TASK, feasible_sources=[NV],
                        infeasible={}, chosen_source=NV,
                        strategy="cross_check", reason="test")
    r = router.execute_cross_check(d, TASK, "prompt", {},
                                   {"utilization": 0.1}, router.POLICY)
    check("CC-3 no secondary",
          r["verdict"] == "NO_SECONDARY" and r["secondary"] is None
          and r["output_text"] == "ONLY",
          r["verdict"])
finally:
    unstub_all()

# =====================================================================
# 9. execute_strategy dispatch + determinism
stub("_nvidia_models_for", lambda task, src: ["m/a", "m/b"])
stub("_model_effective_quality", lambda mid, task: 0.8)
stub("_dispatch_nvidia_model",
     lambda model, prompt, payload, task: make_ex(NV, text="DET"))
try:
    t0 = time.time()
    r1 = router.execute_strategy(war_decision(), {"prompt": "p"})
    r2 = router.execute_strategy(war_decision(), {"prompt": "p"})
    dt = (time.time() - t0) * 1000
    check("ES-1 strategy routing + replay",
          r1["strategy"] == "war_room" and r1["verdict"] == "AGREE"
          and r2["verdict"] == r1["verdict"]
          and [p["model"] for p in r2["panels"]] ==
              [p["model"] for p in r1["panels"]],
          f"dual-dispatch stub latency={dt:.1f}ms for 2 panels")
    r3 = router.execute_strategy(cc_decision(), {"prompt": "p"})
    check("ES-2 cross_check via strategy",
          r3["strategy"] == "cross_check" and "verdict" in r3,
          r3["verdict"])
    s = RoutingDecision(task_features=TASK, feasible_sources=[NV],
                        infeasible={}, chosen_source=NV,
                        strategy="single", reason="t")
    stub("_dispatch", lambda decision, task, prompt, payload: make_ex(NV, text="S"))
    r4 = router.execute_strategy(s, {"prompt": "p"})
    check("ES-3 single unchanged",
          r4["strategy"] == "single" and r4["output_text"] == "S"
          and r4["execution"].status == "success",
          r4["verdict"])
finally:
    unstub_all()

# =====================================================================
# 10. comparator unit tests
c = router.compare_outputs("a\nb\n", "a\nb")
check("CMP-1 exact agree", c["verdict"] == "AGREE", c["verdict"])
c = router.compare_outputs("a\nb1\n", "a\nb2\n")
check("CMP-2 disagree summary",
      c["verdict"] == "DISAGREE" and "first_diff_line=1" in c["diff_summary"]
      and "len_a=" in c["diff_summary"],
      c["diff_summary"].split("\n")[0])
c = router.compare_outputs("  x  \n", "x")
check("CMP-3 normalization", c["verdict"] == "AGREE", c["verdict"])

# =====================================================================
# 11. fallback loop records every execution (war_room panels fail -> exclude)
calls = {"n": 0}


def flaky_nvidia(model, prompt, payload, task):
    calls["n"] += 1
    return make_ex(NV, status="error")


stub("_nvidia_models_for", lambda task, src: ["m/a", "m/b"])
stub("_model_effective_quality", lambda mid, task: 0.8)
stub("_dispatch_nvidia_model", flaky_nvidia)
stub("_dispatch", lambda decision, task, prompt, payload: make_ex(AR, text="FB"))
stub("_rank_key", lambda *a: (0,))
# route_impl: first call -> war_room nvidia; after exclude -> ai-router single
orig_impl = router._route_impl


def fake_impl(task, policy, eval_time, quota, exclude=()):
    if any("nvidia" in e for e in exclude):
        return RoutingDecision(task_features=task, feasible_sources=[AR],
                               infeasible={}, chosen_source=AR,
                               strategy="single", reason="fb")
    return RoutingDecision(task_features=task, feasible_sources=[NV, AR],
                           infeasible={}, chosen_source=NV,
                           strategy="war_room", reason="fb")


stub("_route_impl", fake_impl)
stub("_quota_state", lambda snapshot=None: {"utilization": 0.1, "used": 100,
                                            "remaining_estimate": 4900})
import budget as _b
saved_lock = _b.budget_lock
_b.budget_lock = lambda: SimpleNamespace(close=lambda: None)
# Hermetic ledger: execute_with_fallback ledger-records executions, but
# ledger.record envelopes the record and the envelope forbids floats while
# TaskFeatures carries float fields (precision_requirement, extra values).
# That real contract conflict is filed as a falsification finding (see
# LEDGER-FLOAT-1); this section tests fallback logic, not ledger integration,
# so the record call is stubbed.
import ledger as _ledger_mod
_saved_ledger_record = _ledger_mod.record
_ledger_mod.record = lambda ex: {"execution_id": ex.execution_id,
                                "stubbed": True}
try:
    res = router.execute_with_fallback(
        TASK, {"prompt": "p"}, evaluation_time="2026-10-07T20:00:00Z")
    nvidia_attempts = [a for a in res["attempts"] if "nvidia" in a["source"]]
    ar_attempts = [a for a in res["attempts"] if "ai-router" in a["source"]]
    check("FB-1 fallback records all executions",
          res["fallbacks_used"] == 1 and len(nvidia_attempts) == 2
          and len(ar_attempts) == 1
          and res["execution"].status == "success",
          f"attempts={len(res['attempts'])} fallbacks={res['fallbacks_used']}")
finally:
    _b.budget_lock = saved_lock
    _ledger_mod.record = _saved_ledger_record
    unstub_all()

# =====================================================================
# 12. war_room against the REAL _nvidia_models_for sort.
# F2 (factory-fix-002): the old tests stubbed _nvidia_models_for AND
# _model_effective_quality, so the real sort order was never exercised.
# Here only the HTTP layer (_dispatch_nvidia_model) is stubbed — zero
# NVIDIA cost. The registry lookup and quality data are fixtures, but
# _nvidia_models_for, _quality, and _model_effective_quality run for real.
_fixtmp = Path(tempfile.mkdtemp(prefix="strat-fixture-"))
_fixture_cap = _fixtmp / "capability.json"
_fixture_cap.write_text(json.dumps({
    "quality": {
        # reasoning -> cells "arithmetic", "needle" (TASK_QUALITY_MAP).
        "m/zz-high": {"arithmetic": {"score": 0.9}},
        "m/aa-mid": {"arithmetic": {"score": 0.9}},   # tie -> model_id ASC
        "m/mm-low": {"arithmetic": {"score": 0.3}},
        "m/badscore": {"arithmetic": {"score": "not-a-number"}},  # -> -1.0
    }}))


def _fixture_source():
    def cap(measured):
        return Capability(name="input_capacity_tokens:x", measured=measured)
    return SimpleNamespace(capabilities={
        "input_capacity_tokens:m/zz-high": cap(1000000),
        "input_capacity_tokens:m/aa-mid": cap(1000000),
        "input_capacity_tokens:m/mm-low": cap(1000000),
        "input_capacity_tokens:m/badscore": cap(1000000),
        "input_capacity_tokens:m/tiny": cap(100),       # too small: excluded
        "input_capacity_tokens:m/unmeasured": cap(None),  # unmeasured: excluded
        "latency_ms": cap(50),  # not an input-capacity cap: ignored
    })


_REAL_SORT_TASK = TaskFeatures(task_class="reasoning", input_size=60000,
                               extra={"purpose": "t", "value": 0.9})

stub("reg", SimpleNamespace(load=lambda: {NV: _fixture_source()}))
_saved_cap_json = router.CAPABILITY_JSON
router.CAPABILITY_JSON = _fixture_cap
call_order = []
texts = {"m/aa-mid": "MID ANSWER", "m/zz-high": "HIGH ANSWER",
         "m/mm-low": "LOW", "m/badscore": "BAD"}
stub("_dispatch_nvidia_model",
     lambda model, prompt, payload, task: (
         call_order.append(model),
         make_ex(NV, text=texts[model]))[1])
try:
    # The real sort, unfiltered: quality desc, model_id ASC on ties,
    # unknown quality -> -1.0 last, unmeasured/too-small excluded.
    ordered = router._nvidia_models_for(_REAL_SORT_TASK,
                                        _fixture_source())
    check("WR-7 real sort order",
          ordered == ["m/aa-mid", "m/zz-high", "m/mm-low", "m/badscore"],
          str(ordered))
    r = router.execute_war_room(
        RoutingDecision(task_features=_REAL_SORT_TASK,
                        feasible_sources=[NV, AR], infeasible={},
                        chosen_source=NV, strategy="war_room", reason="t"),
        _REAL_SORT_TASK, "prompt", {})
    check("WR-8 war_room follows real sort",
          call_order == ["m/aa-mid", "m/zz-high"]
          and [p["model"] for p in r["panels"]] == ["m/aa-mid", "m/zz-high"],
          f"call_order={call_order}")
    check("WR-9 excluded models never dispatched",
          not any(m in call_order
                  for m in ("m/tiny", "m/unmeasured", "m/mm-low", "m/badscore")),
          f"call_order={call_order}")
    # Disagreement: real effective qualities decide (both 0.9 -> tie ->
    # model_id tiebreak picks m/zz-high).
    check("WR-10 disagree resolved by real effective quality",
          r["verdict"] == "DISAGREE" and r["contested"]
          and r["output_text"] == "HIGH ANSWER",
          f"verdict={r['verdict']} out={r['output_text']!r}")
finally:
    router.CAPABILITY_JSON = _saved_cap_json
    unstub_all()

# =====================================================================
# 13. cross_check with a secondary candidate absent from the registry —
# IV-2026-10-08-UNREG-SRC-1: fail closed with an honest verdict, never a
# bare KeyError. Hermetic: the registry is stubbed, no real registry read.
GHOST = "ghost/ghost-source@v1"
stub("_nvidia_models_for", lambda task, src: ["m/a"])
stub("_dispatch_nvidia_model",
     lambda model, prompt, payload, task: make_ex(NV, text="CC SAME"))
stub("_rank_key", lambda *a: (0,))
stub("reg", SimpleNamespace(load=lambda: {NV: fake_source()}))
try:
    d = RoutingDecision(task_features=TASK,
                        feasible_sources=[NV, GHOST],
                        infeasible={}, chosen_source=NV,
                        strategy="cross_check", reason="test")
    r = router.execute_cross_check(d, TASK, "prompt", {},
                                   {"utilization": 0.1}, router.POLICY)
    check("CC-4 unregistered secondary fails closed, no KeyError",
          r["verdict"] == "SECONDARY_UNAVAILABLE"
          and r["secondary"] is None
          and GHOST in r["unregistered_candidates"]
          and r["output_text"] == "CC SAME"
          and len(r["executions"]) == 1,
          f"verdict={r['verdict']} unreg={r['unregistered_candidates']}")
finally:
    unstub_all()

# Mixed: one known + one ghost -> ghost skipped and recorded,
# the known candidate still cross-checked.
stub("_nvidia_models_for", lambda task, src: ["m/a"])
stub("_dispatch_nvidia_model",
     lambda model, prompt, payload, task: make_ex(NV, text="CC SAME"))
stub("_rank_key", lambda *a: (0,))
stub("reg", SimpleNamespace(load=lambda: {NV: fake_source(),
                                          AR: fake_source()}))
stub("_dispatch",
     lambda decision, task, prompt, payload: make_ex(AR, text="CC SAME"))
try:
    d2 = RoutingDecision(task_features=TASK,
                         feasible_sources=[NV, AR, GHOST],
                         infeasible={}, chosen_source=NV,
                         strategy="cross_check", reason="test")
    r2 = router.execute_cross_check(d2, TASK, "prompt", {},
                                    {"utilization": 0.1}, router.POLICY)
    check("CC-5 mixed known/ghost: ghost skipped, known cross-checked",
          r2["verdict"] == "AGREE"
          and r2["secondary"]["source"] == AR
          and GHOST in r2["unregistered_candidates"],
          f"verdict={r2['verdict']} secondary={r2['secondary']}")
finally:
    unstub_all()

# CC-6: primary-path ghost in cross_check — stale decision naming a source
# absent from the registry. Must fail closed with a clean verdict and the
# ghost recorded, never a bare KeyError (the ~L778 defect, D8).
stub("reg", SimpleNamespace(load=lambda: {NV: fake_source()}))
try:
    dg = RoutingDecision(task_features=TASK,
                         feasible_sources=[NV, GHOST],
                         infeasible={}, chosen_source=GHOST,
                         strategy="cross_check", reason="test")
    rg = router.execute_cross_check(dg, TASK, "prompt", {},
                                    {"utilization": 0.1}, router.POLICY)
    check("CC-6 primary ghost fails closed, no KeyError",
          rg["verdict"] == "PRIMARY_FAILED"
          and rg["secondary"] is None
          and GHOST in rg["unregistered_candidates"]
          and rg["execution"].status == "error"
          and len(rg["executions"]) == 1,
          f"verdict={rg['verdict']} unreg={rg['unregistered_candidates']}")
finally:
    unstub_all()

# CC-7: feasible_sources=None — RT5-2026-10-08-XCHECK-MALFORMED.
# Must fail closed (NO_SECONDARY), never TypeError.
stub("_nvidia_models_for", lambda task, src: ["m/a"])
stub("_dispatch_nvidia_model",
     lambda model, prompt, payload, task: make_ex(NV, text="CC SAME"))
stub("reg", SimpleNamespace(load=lambda: {NV: fake_source()}))
try:
    dn = RoutingDecision(task_features=TASK,
                         feasible_sources=None,
                         infeasible={}, chosen_source=NV,
                         strategy="cross_check", reason="test")
    rn = router.execute_cross_check(dn, TASK, "prompt", {},
                                    {"utilization": 0.1}, router.POLICY)
    check("CC-7 feasible_sources=None fails closed, no TypeError",
          rn["verdict"] == "NO_SECONDARY"
          and rn["unregistered_candidates"] == [],
          f"verdict={rn['verdict']}")
finally:
    unstub_all()

# CC-8: non-string feasible_sources entries — must be filtered, never
# AttributeError/TypeError on .startswith.
stub("_nvidia_models_for", lambda task, src: ["m/a"])
stub("_dispatch_nvidia_model",
     lambda model, prompt, payload, task: make_ex(NV, text="CC SAME"))
stub("_rank_key", lambda *a: (0,))
stub("reg", SimpleNamespace(load=lambda: {NV: fake_source(),
                                          AR: fake_source()}))
try:
    dm = RoutingDecision(task_features=TASK,
                         feasible_sources=[NV, None, 42, GHOST],
                         infeasible={}, chosen_source=NV,
                         strategy="cross_check", reason="test")
    rm = router.execute_cross_check(dm, TASK, "prompt", {},
                                    {"utilization": 0.1}, router.POLICY)
    check("CC-8 non-string feasible_sources filtered, no crash",
          rm["verdict"] == "SECONDARY_UNAVAILABLE"
          and GHOST in rm["unregistered_candidates"],
          f"verdict={rm['verdict']} unreg={rm['unregistered_candidates']}")
finally:
    unstub_all()

# WR-11: primary-path ghost in war_room — same defect class as the
# cross_check primary (~L778), unwrapped bare index at old L712.
# Must fail closed ALL_FAILED, never a bare KeyError.
stub("reg", SimpleNamespace(load=lambda: {NV: fake_source()}))
try:
    dw = RoutingDecision(task_features=TASK,
                         feasible_sources=[NV, AR],
                         infeasible={}, chosen_source=GHOST,
                         strategy="war_room", reason="test")
    rw = router.execute_war_room(dw, TASK, "prompt", {})
    check("WR-11 war_room primary ghost fails closed, no KeyError",
          rw["verdict"] == "ALL_FAILED"
          and len(rw["panels"]) == 1
          and rw["execution"].status == "error",
          f"verdict={rw['verdict']} panels={len(rw['panels'])}")
finally:
    unstub_all()

print()
n_pass = sum(1 for r, _, _ in results if r == PASS)
print(f"{n_pass}/{len(results)} strategy tests pass")
sys.exit(0 if n_pass == len(results) else 1)
