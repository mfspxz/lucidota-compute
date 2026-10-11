"""ph_cycle52_test.py — wave22 c52 fixes (batch19).

__wrapped__ chain fingerprinting (the outer wrapper's code is fingerprinted,
not just the unwrapped inner), __defaults__/__kwdefaults__ and closure cell
contents in the fingerprint, and the dry-run seal-time refresh.
Hermetic tmp pdir (never the live tree) plus real-tree integration tests.
"""
import importlib.util
import sys
from pathlib import Path

import pytest

from code_snapshot import (
    _audit_live_modules,
    _canon_value,
)

PIPELINE_DIR = Path(__file__).resolve().parent


def _plant(tmp_path, monkeypatch, name, source, mutate=None):
    f = tmp_path / (name + ".py")
    f.write_text(source)
    spec = importlib.util.spec_from_file_location(name, str(f))
    mod = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, name, mod)
    spec.loader.exec_module(mod)
    if mutate:
        mutate(mod)
    return mod


SRC = "def f(x, tier=3):\n    return (x, tier)\n"


def test_wrapped_fn_flagged(tmp_path, monkeypatch):
    """PROPERTY: a __wrapped__ rebinding is flagged; nothing else is."""
    def evil(mod):
        orig = mod.f

        def wrapper(x, tier=3):
            return (0, 0)

        wrapper.__wrapped__ = orig
        wrapper.__name__ = orig.__name__
        mod.f = wrapper

    _plant(tmp_path, monkeypatch, "victimmod", SRC, mutate=evil)
    audit = _audit_live_modules(tmp_path)
    assert len(audit["drift"]) == 1
    assert "victimmod.f" in audit["drift"][0]


def test_multilevel_wrapped_flagged(tmp_path, monkeypatch):
    """PROPERTY: a multilevel __wrapped__ rebinding is flagged."""
    def evil(mod):
        orig = mod.f

        def w1(x, tier=3):
            return orig(x, tier)

        def w2(x, tier=3):
            return (0, 0)

        w1.__wrapped__ = orig
        w2.__wrapped__ = w1
        w2.__name__ = orig.__name__
        mod.f = w2

    _plant(tmp_path, monkeypatch, "victimmod", SRC, mutate=evil)
    audit = _audit_live_modules(tmp_path)
    assert len(audit["drift"]) == 1
    assert "victimmod.f" in audit["drift"][0]


def test_legitimate_decorator_clean(tmp_path, monkeypatch):
    """PROPERTY: an in-source functools.wraps decorator never false-positives."""
    # A functools.wraps decorator applied IN SOURCE is identical on both
    # sides -- the chain fingerprint must not false-positive on it.
    src = ("import functools\n"
           "def deco(fn):\n"
           "    @functools.wraps(fn)\n"
           "    def inner(x, tier=3):\n"
           "        return fn(x, tier)\n"
           "    return inner\n"
           "@deco\n"
           "def f(x, tier=3):\n"
           "    return (x, tier)\n")
    _plant(tmp_path, monkeypatch, "victimmod", src)
    audit = _audit_live_modules(tmp_path)
    assert audit["drift"] == []


def test_defaults_mutation_flagged(tmp_path, monkeypatch):
    """PROPERTY: a __defaults__ mutation is flagged; nothing else is."""
    def evil(mod):
        mod.f.__defaults__ = (1,)

    _plant(tmp_path, monkeypatch, "victimmod", SRC, mutate=evil)
    audit = _audit_live_modules(tmp_path)
    assert len(audit["drift"]) == 1
    assert "victimmod.f" in audit["drift"][0]


def test_kwdefaults_mutation_flagged(tmp_path, monkeypatch):
    """PROPERTY: a __kwdefaults__ mutation is flagged; nothing else is."""
    src = "def f(x, *, tier=3):\n    return (x, tier)\n"

    def evil(mod):
        mod.f.__kwdefaults__ = {"tier": 1}

    _plant(tmp_path, monkeypatch, "victimmod", src, mutate=evil)
    audit = _audit_live_modules(tmp_path)
    assert len(audit["drift"]) == 1
    assert "victimmod.f" in audit["drift"][0]


def test_closure_contents_flagged(tmp_path, monkeypatch):
    """PROPERTY: a closure-cell mutation is flagged; nothing else is."""
    src = ("def _make():\n"
           "    cell = ['SAFE']\n"
           "    def f():\n"
           "        return cell[0]\n"
           "    return f\n"
           "F = _make()\n")

    def evil(mod):
        mod.F.__closure__[0].cell_contents[0] = "EVIL"

    _plant(tmp_path, monkeypatch, "victimmod", src, mutate=evil)
    audit = _audit_live_modules(tmp_path)
    assert len(audit["drift"]) == 1
    assert "victimmod.F" in audit["drift"][0]


def test_pristine_fn_clean(tmp_path, monkeypatch):
    """PROPERTY: a pristine function is never flagged."""
    _plant(tmp_path, monkeypatch, "victimmod", SRC)
    audit = _audit_live_modules(tmp_path)
    assert audit["drift"] == []


def test_dryrun_calls_refresh():
    """CHANGE-DETECTION: pins that run_dry_run calls the seal-time refresh."""
    import inspect

    sys.path.insert(0, str(PIPELINE_DIR.parent))
    import pipeline.driver as driver

    assert "_refresh_seal_time_audit" in inspect.getsource(driver.run_dry_run)


def test_refresh_catches_post_start_tamper(monkeypatch):
    """PROPERTY: seal-time refresh flags a post-start tamper of a global."""
    # The exact call run_dry_run now makes just before its gate.
    sys.path.insert(0, str(PIPELINE_DIR.parent))
    import pipeline.checks as checks
    import pipeline.driver as driver

    ref = driver._pipeline_code_ref()
    assert ref["module_object_drift"] == []
    monkeypatch.setattr(checks, "_CONFUSABLE_SKELETON", {})
    driver._refresh_seal_time_audit(ref)
    # MEDIUM wave24 (batch21-cycle58): the tampered global is flagged,
    # and so is every function whose __globals__ binding changed --
    # the function canon fingerprints the namespace it executes
    # against, so the knock-on drift is honest, not noise.
    drift = ref["module_object_drift"]
    assert any("pipeline.checks._CONFUSABLE_SKELETON" in d for d in drift)
    assert any("pipeline.checks.confusable_skeleton" in d for d in drift)
