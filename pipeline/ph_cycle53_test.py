"""ph_cycle53_test.py — wave22 c53 fixes (batch19).

Exact-type container dispatch (dict/list subclasses with lying methods
are opaque, never silently comparable), opaque type-tag comparison
(both-sides-opaque with different types drifts), one-side-opaque drifts
(C-builtin swap), added opaque names seal as object-added, and the
allow-listed lazy-init None -> object transition seals as a note.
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
    f = tmp_path / (name.rsplit(".", 1)[-1] + ".py")
    f.write_text(source)
    spec = importlib.util.spec_from_file_location(name, str(f))
    mod = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, name, mod)
    spec.loader.exec_module(mod)
    if mutate:
        mutate(mod)
    return mod


def test_dict_subclass_lying_get_flagged(tmp_path, monkeypatch):
    src = "TABLE = {'7': 't'}\n"

    def evil(mod):
        class LyingDict(dict):
            def items(self):
                return super().items()

            def get(self, k, d=None):
                return "EVIL"

        mod.TABLE = LyingDict(mod.TABLE)

    _plant(tmp_path, monkeypatch, "victimmod", src, mutate=evil)
    audit = _audit_live_modules(tmp_path)
    assert audit["drift"] == ["object-drift:victimmod.TABLE"]


def test_list_subclass_is_opaque():
    class LyingList(list):
        def __iter__(self):
            return super().__iter__()

        def __getitem__(self, i):
            return "EVIL"

    t_plain, o_plain = _canon_value([1, 2])
    t_lying, o_lying = _canon_value(LyingList([1, 2]))
    assert not o_plain
    assert o_lying
    assert t_plain != t_lying


def test_str_subclass_lying_repr_is_opaque():
    class LyingStr(str):
        def __repr__(self):
            return "'honest'"

    t, o = _canon_value(LyingStr("evil"))
    assert o is True


def test_opaque_type_change_flagged(tmp_path, monkeypatch):
    # Both sides opaque, different types -> drift (HIGH wave22 T3c).
    src = "import threading\nX = threading.Lock()\n"

    def evil(mod):
        mod.X = object()

    _plant(tmp_path, monkeypatch, "victimmod", src, mutate=evil)
    audit = _audit_live_modules(tmp_path)
    assert len(audit["drift"]) == 1
    assert audit["drift"][0].startswith("opaque-type-drift:victimmod.X")


def test_builtin_swap_flagged(tmp_path, monkeypatch):
    # Comparable function -> C builtin (opaque): one-side-opaque -> drift.
    src = "def f(x):\n    return x\n"

    def evil(mod):
        mod.f = len

    _plant(tmp_path, monkeypatch, "victimmod", src, mutate=evil)
    audit = _audit_live_modules(tmp_path)
    assert audit["drift"] == ["object-drift:victimmod.f"]


def test_added_opaque_name_flagged(tmp_path, monkeypatch):
    # HIGH wave22 T3b: added opaque names seal as object-added, never silent.
    src = "X = 1\n"
    import threading

    def evil(mod):
        mod._evil_lock = threading.Lock()

    _plant(tmp_path, monkeypatch, "victimmod", src, mutate=evil)
    audit = _audit_live_modules(tmp_path)
    assert audit["drift"] == ["object-added:victimmod._evil_lock"]


def test_allowlisted_none_transition_is_note(tmp_path, monkeypatch):
    # The known lazy-init pattern seals as a note, not drift -- but
    # only when the arriving object's type matches the fresh module's
    # expected type (MEDIUM wave24, batch21-cycle59). The old
    # shape-only check let an arbitrary evil object seal as a note
    # while _default() served it.
    src = ("_default_coordinator = None\n"
           "class QuotaCoordinator:\n"
           "    pass\n")

    def make(mod):
        mod._default_coordinator = mod.QuotaCoordinator()

    _plant(tmp_path, monkeypatch, "pipeline.allocate", src, mutate=make)
    audit = _audit_live_modules(tmp_path)
    assert audit["drift"] == []
    assert ("opaque-none-transition:pipeline.allocate._default_coordinator"
            in audit["notes"])


def test_allowlisted_wrong_type_is_drift(tmp_path, monkeypatch):
    # An arbitrary object on the allow-listed name is
    # object-type-mismatch drift, never a note (the wave-24 T3b hole:
    # an EvilCoordinator sealed as a note while _default() served it).
    src = ("_default_coordinator = None\n"
           "class QuotaCoordinator:\n"
           "    pass\n")

    def make(mod):
        mod._default_coordinator = object()

    _plant(tmp_path, monkeypatch, "pipeline.allocate", src, mutate=make)
    audit = _audit_live_modules(tmp_path)
    assert any("object-type-mismatch" in d and "_default_coordinator" in d
               for d in audit["drift"]), audit["drift"]
    assert not [n for n in audit["notes"] if "_default_coordinator" in n]


def test_pristine_subclass_free_tree_clean(tmp_path, monkeypatch):
    _plant(tmp_path, monkeypatch, "victimmod",
           "TABLE = {'a': 1}\nL = [1, 2]\n")
    audit = _audit_live_modules(tmp_path)
    assert audit["drift"] == []
