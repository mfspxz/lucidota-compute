"""ph_cycle48_test.py — wave20 sys.modules pre-seeding fix (batch17).

The import-time snapshot binds DISK bytes; Python executes MODULE
OBJECTS. The seal-time live-module audit (_audit_live_modules) binds
the executed objects: origin binding + canonical state digest vs a
fresh exec of the disk bytes. These tests use a hermetic tmp pdir
(never the live tree) plus one integration test on the real tree.
"""
import importlib.util
import sys
import threading
from pathlib import Path

import pytest

from code_snapshot import (
    _audit_live_modules,
    _canon_value,
    _module_state_digest,
)

PIPELINE_DIR = Path(__file__).resolve().parent


def _plant(tmp_path, monkeypatch, name, source, mutate=None):
    """Write source to tmp, exec as `name`, plant in sys.modules."""
    f = tmp_path / (name + ".py")
    f.write_text(source)
    spec = importlib.util.spec_from_file_location(name, str(f))
    mod = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, name, mod)
    spec.loader.exec_module(mod)
    if mutate:
        mutate(mod)
    return mod


SRC = "TABLE = {'a': 1, 'b': 2}\n\ndef f(x):\n    return x + 1\n"


def test_pristine_no_drift(tmp_path, monkeypatch):
    """PROPERTY: a pristine module is never flagged."""
    _plant(tmp_path, monkeypatch, "victimmod", SRC)
    audit = _audit_live_modules(tmp_path)
    assert audit["drift"] == []
    assert "victimmod" in audit["audited"]


def test_neutered_data_flagged(tmp_path, monkeypatch):
    """PROPERTY: a tampered global is flagged; nothing else is."""
    _plant(tmp_path, monkeypatch, "victimmod", SRC,
           mutate=lambda m: setattr(m, "TABLE", {}))
    audit = _audit_live_modules(tmp_path)
    assert len(audit["drift"]) == 1
    assert "victimmod.TABLE" in audit["drift"][0]


def test_patched_fn_flagged(tmp_path, monkeypatch):
    """PROPERTY: a swapped function is flagged; nothing else is."""
    def evil(mod):
        mod.f = lambda x: 0  # noqa: E731
    _plant(tmp_path, monkeypatch, "victimmod", SRC, mutate=evil)
    audit = _audit_live_modules(tmp_path)
    assert len(audit["drift"]) == 1
    assert "victimmod.f" in audit["drift"][0]


def test_added_attr_flagged(tmp_path, monkeypatch):
    """PROPERTY: an injected attribute is flagged; nothing else is."""
    _plant(tmp_path, monkeypatch, "victimmod", SRC,
           mutate=lambda m: setattr(m, "_BACKDOOR", 1))
    audit = _audit_live_modules(tmp_path)
    assert len(audit["drift"]) == 1
    assert "victimmod._BACKDOOR" in audit["drift"][0]


def test_removed_attr_flagged(tmp_path, monkeypatch):
    """PROPERTY: a deleted attribute is flagged; nothing else is."""
    _plant(tmp_path, monkeypatch, "victimmod", SRC,
           mutate=lambda m: delattr(m, "TABLE"))
    audit = _audit_live_modules(tmp_path)
    assert len(audit["drift"]) == 1
    assert "victimmod.TABLE" in audit["drift"][0]


def test_origin_mismatch(tmp_path, monkeypatch):
    other = tmp_path / "other"
    other.mkdir()
    f1 = tmp_path / "victimmod.py"
    f1.write_text(SRC)
    f2 = other / "victimmod.py"
    f2.write_text(SRC)
    # forward target pipeline.victimmod expects tmp/victimmod.py...
    spec = importlib.util.spec_from_file_location(
        "pipeline.victimmod", str(f2))
    mod = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, "pipeline.victimmod", mod)
    spec.loader.exec_module(mod)
    audit = _audit_live_modules(tmp_path)
    # PROPERTY: a foreign origin is flagged exactly once.
    assert len(audit["drift"]) == 1
    assert "pipeline.victimmod" in audit["drift"][0]


def test_not_loaded_no_drift(tmp_path):
    """PROPERTY: an unloaded module is never flagged."""
    (tmp_path / "victimmod.py").write_text(SRC)
    audit = _audit_live_modules(tmp_path)
    assert audit["drift"] == []
    assert "pipeline.victimmod" in audit["not_loaded"]


def test_both_sides_opaque_same_type_clean(tmp_path, monkeypatch):
    """PROPERTY: honest-unknown (both-sides-opaque, same type) stays clean."""
    # A name opaque on BOTH sides with the SAME type stays honest-unknown.
    src = "import threading\nLOCK = threading.Lock()\n"
    _plant(tmp_path, monkeypatch, "victimmod", src)
    audit = _audit_live_modules(tmp_path)
    assert audit["drift"] == []
    assert audit["opaque"]["victimmod"] == ["LOCK"]


def test_one_side_opaque_is_drift(tmp_path, monkeypatch):
    """PROPERTY: None -> opaque-object is flagged; nothing else is."""
    # HIGH wave22 T3b (batch19-cycle53): None -> opaque-object is no
    # longer silently accepted -- only allow-listed lazy-init names
    # (allocate._default_coordinator) seal as notes.
    src = "SINGLETON = None\n"

    def make(mod):
        mod.SINGLETON = object()  # runtime-mutated, opaque

    _plant(tmp_path, monkeypatch, "victimmod", src, mutate=make)
    audit = _audit_live_modules(tmp_path)
    assert len(audit["drift"]) == 1
    assert "victimmod.SINGLETON" in audit["drift"][0]


def test_sysmodules_restored(tmp_path):
    """PROPERTY: the exec baseline never leaks probe names into sys.modules."""
    from code_snapshot import _exec_baseline_guarded
    f = tmp_path / "prober.py"
    f.write_text("import sys\nsys.modules['zz_probe_xyz'] = object()\nX = 1\n")
    _exec_baseline_guarded(str(f), "prober")
    assert "zz_probe_xyz" not in sys.modules


def test_canon_deterministic(tmp_path, monkeypatch):
    """PROPERTY: the module-state canon is deterministic."""
    _plant(tmp_path, monkeypatch, "victimmod", SRC)
    mod = sys.modules["victimmod"]
    d1, _, _, _ = _module_state_digest(mod)
    d2, _, _, _ = _module_state_digest(mod)
    assert d1 == d2


def test_canon_format_pinned():
    """CHANGE-DETECTION: pins the canon value format; update freely if
    the format changes (this is a format pin, not a security proof)."""
    t, o = _canon_value({"k": [1, 2, (3,)]})
    assert o is False and t == "{'k':[1,2,(3)]}"


def test_code_ref_seals_audit():
    """MIXED: no false drift on the real tree (PROPERTY); seals field
    names and attests strings (CHANGE-DETECTION)."""

    sys.path.insert(0, str(PIPELINE_DIR.parent))
    import pipeline.driver as driver
    ref = driver._pipeline_code_ref()
    assert isinstance(ref["module_object_drift"], list)
    assert ref["module_object_drift"] == []
    assert isinstance(ref["module_object_audit"], dict)
    assert "live sys.modules objects" in ref["attests"]
    assert ref["code_ref_drift"] == []


def test_refresh_catches_midrun_patch(monkeypatch):
    """PROPERTY: seal-time refresh flags a mid-run tamper of a global.

    The tampered global is flagged, and so is every function whose
    __globals__ binding changed (MEDIUM wave24, batch21-cycle58) -- the
    function canon fingerprints the namespace it executes against, so
    the knock-on drift is honest, not noise.
    """
    sys.path.insert(0, str(PIPELINE_DIR.parent))
    import pipeline.checks as checks
    import pipeline.driver as driver
    monkeypatch.setattr(checks, "_CONFUSABLE_SKELETON", {})
    ref = {}
    driver._refresh_seal_time_audit(ref)
    drift = ref["module_object_drift"]
    assert any("pipeline.checks._CONFUSABLE_SKELETON" in d for d in drift)
    assert any("pipeline.checks.confusable_skeleton" in d for d in drift)
