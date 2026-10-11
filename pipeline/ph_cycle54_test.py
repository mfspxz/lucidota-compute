"""ph_cycle54_test.py — wave22 c54 fixes (batch19).

No depth cap (cycles detected by identity), loader origin cross-check,
seal-time-only attestation wording, identity-discontinuity detection,
mid-run tripwire, and baseline namespace isolation (evict live
pipeline.* during fresh execs).
"""
import importlib.util
import sys
from pathlib import Path

import pytest

from code_snapshot import (
    _audit_live_modules,
    _canon_value,
    _exec_baseline_guarded,
)

PIPELINE_DIR = Path(__file__).resolve().parent


def _plant(tmp_path, monkeypatch, name, source, mutate=None):
    f = tmp_path / (name.rsplit(".", 1)[-1] + ".py")
    f.write_text(source)
    spec = importlib.util.spec_from_file_location(name, str(f))
    mod = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, name, mod)
    spec.loader.exec_module(mod)
    if mutate:
        mutate(mod)
    return mod


def test_deep_leaf_tamper_flagged(tmp_path, monkeypatch):
    """PROPERTY: a deep leaf tamper is always flagged. Name-membership +
    cardinality (R-7): the exact "object-drift:..." label string is
    mechanism vocabulary -- a fingerprint-mechanism change must not
    force an expectation rewrite (the batch-21 failure shape)."""
    # HIGH wave22 T3a: no depth cap -- a deep leaf tamper drifts.
    src = ("CFG = {'l1': {'l2': {'l3': {'l4': {'l5': {'l6': {'l7': "
           "{'secret': 'ORIGINAL'}}}}}}}}\n")

    def evil(mod):
        mod.CFG["l1"]["l2"]["l3"]["l4"]["l5"]["l6"]["l7"]["secret"] = \
            "TAMPERED"

    _plant(tmp_path, monkeypatch, "victimmod", src, mutate=evil)
    audit = _audit_live_modules(tmp_path)
    assert len(audit["drift"]) == 1
    assert "victimmod.CFG" in audit["drift"][0]


def test_deep_pristine_clean(tmp_path, monkeypatch):
    src = ("CFG = {'l1': {'l2': {'l3': {'l4': {'l5': {'l6': {'l7': "
           "{'secret': 'ORIGINAL'}}}}}}}}\n")
    _plant(tmp_path, monkeypatch, "victimmod", src)
    audit = _audit_live_modules(tmp_path)
    assert audit["drift"] == []


def test_cycle_is_opaque_no_hang():
    # MIXED: opaque=cycle never hangs (PROPERTY); <cycle> tag rendering (CHANGE-DETECTION)
    cyc = {}
    cyc["self"] = cyc
    t, o = _canon_value(cyc)
    assert o is True
    assert "<cycle>" in t


def test_shared_dag_not_a_cycle():
    # MIXED: shared refs comparable (PROPERTY); <cycle> tag absence (CHANGE-DETECTION)
    # Shared (not nested) references are comparable, not <cycle>.
    shared = [1, 2]
    d = {"a": shared, "b": shared}
    t, o = _canon_value(d)
    assert o is False
    assert "<cycle>" not in t


def test_loader_mismatch_flagged(tmp_path, monkeypatch):
    """PROPERTY: a spec-origin/loader-path mismatch is always flagged.
    Name-membership + cardinality (R-7): the "origin-loader-mismatch:"
    label prefix is mechanism vocabulary."""
    # LOW wave22: spec origin and loader path must agree.
    f = tmp_path / "victimmod.py"
    f.write_text("X = 1\n")
    spec = importlib.util.spec_from_file_location(
        "pipeline.victimmod", str(f))
    mod = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, "pipeline.victimmod", mod)
    spec.loader.exec_module(mod)

    class FakeLoader:
        path = "/tmp/elsewhere/victimmod.py"

    mod.__loader__ = FakeLoader()
    audit = _audit_live_modules(tmp_path)
    assert len(audit["drift"]) == 1
    assert any("pipeline.victimmod" in d for d in audit["drift"])


def test_attests_is_seal_time_only():
    # CHANGE-DETECTION: pins attestation wording; update freely on behavior change; never cite as proof
    sys.path.insert(0, str(PIPELINE_DIR.parent))
    import pipeline.driver as driver

    ref = driver._pipeline_code_ref()
    att = ref["attests"]
    assert "AT SEAL TIME" in att
    assert "Does NOT attest the code that executed" in att


def test_identity_discontinuity_flagged():
    """PROPERTY: an identity discontinuity (tamper -> re-exec pristine ->
    restore NEW objects: canon matches but identity changed) is always
    flagged. Name-membership + cardinality (R-7): the
    "object-identity-changed:" label prefix is mechanism vocabulary."""
    # Tamper -> re-exec pristine -> restore NEW objects: canon matches
    # but identity changed -> drift.
    sys.path.insert(0, str(PIPELINE_DIR.parent))
    import pipeline.checks as checks
    import pipeline.driver as driver

    ref = driver._pipeline_code_ref()
    assert ref["module_object_drift"] == []
    orig = checks._CONFUSABLE_SKELETON
    try:
        checks._CONFUSABLE_SKELETON = dict(orig)  # new object, same canon
        driver._refresh_seal_time_audit(ref)
        assert len(ref["module_object_drift"]) == 1
        assert any("pipeline.checks._CONFUSABLE_SKELETON" in d
                   for d in ref["module_object_drift"])
    finally:
        checks._CONFUSABLE_SKELETON = orig


def test_restore_identical_object_invisible_documented():
    # Structural bound: restoring the IDENTICAL object stays clean.
    sys.path.insert(0, str(PIPELINE_DIR.parent))
    import pipeline.checks as checks
    import pipeline.driver as driver

    ref = driver._pipeline_code_ref()
    orig = checks._CONFUSABLE_SKELETON
    try:
        checks._CONFUSABLE_SKELETON = {}
        checks._CONFUSABLE_SKELETON = orig
        driver._refresh_seal_time_audit(ref)
        assert ref["module_object_drift"] == []
    finally:
        checks._CONFUSABLE_SKELETON = orig


def test_midrun_tripwire_records():
    """PROPERTY: an unrestored mid-run tamper is always recorded by the
    tripwire. Name-membership + cardinality (R-7): the exact
    "midrun-object-drift:..." label string is mechanism vocabulary."""
    sys.path.insert(0, str(PIPELINE_DIR.parent))
    import pipeline.checks as checks
    import pipeline.driver as driver

    ref = driver._pipeline_code_ref()
    orig = checks._CONFUSABLE_SKELETON
    try:
        checks._CONFUSABLE_SKELETON = {}  # mid-run tamper, not restored
        driver._midrun_object_tripwire(ref)
        assert len(ref["midrun_object_drift"]) == 1
        assert "pipeline.checks" in ref["midrun_object_drift"][0]
    finally:
        checks._CONFUSABLE_SKELETON = orig


def test_baseline_does_not_inherit_live_tamper(monkeypatch):
    # HIGH wave22 T5a: `from pipeline.checks import X` during the
    # baseline exec must re-load pristine bytes, not live sys.modules.
    sys.path.insert(0, str(PIPELINE_DIR.parent))
    import pipeline.checks as checks

    orig = checks.check_composition

    def blind(*a, **k):
        return {"tampered": True}

    blind.__wrapped__ = orig
    monkeypatch.setattr(checks, "check_composition", blind)
    fresh = _exec_baseline_guarded(
        str(PIPELINE_DIR / "driver.py"), "pipeline.driver")
    assert fresh._check_composition is not blind
    # live tree untouched by the baseline
    assert sys.modules["pipeline.checks"].check_composition is blind
