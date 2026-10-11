"""PH cycle 58: wave-24 function-surface fixes (HIGH x3).

_canon_function now fingerprints the __globals__ values the code
actually reads (co_names): types.FunctionType(same_code, evil_globals)
can no longer rebind invisibly -- bytecode is not behavior when the
namespace is swapped. The class branch unwraps __func__ only for EXACT
staticmethod/classmethod: a forged descriptor exposing an innocent
__func__ while __get__ serves evil seals the class opaque and drifts
via the one-side-opaque rule. The metaclass's attrs (incl.
__call__/__new__/__init__) join the class canon: evil-metaclass
recreation with identical attrs now drifts.
"""
import sys
import types
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))

from code_snapshot import (  # noqa: E402
    _audit_live_modules,
    _canon_value,
)
import checks  # noqa: E402
import allocate  # noqa: E402


def _drift(frag):
    return [d for d in _audit_live_modules()["drift"] if frag in d]


def test_globals_swap_changes_function_canon():
    """PROPERTY: a __globals__ namespace swap changes the function canon."""
    orig = checks.compare_calculate
    evil_globals = dict(orig.__globals__)
    evil_globals["_compare_artifact"] = lambda *a, **k: "EVIL"
    swapped = types.FunctionType(orig.__code__, evil_globals,
                                 orig.__name__, orig.__defaults__)
    t_live, _ = _canon_value(orig)
    t_evil, _ = _canon_value(swapped)
    assert t_live != t_evil


def test_globals_swap_flags_in_audit():
    """PROPERTY: a live __globals__ swap is flagged; restoring clears it."""
    orig = checks.compare_calculate
    try:
        evil_globals = dict(orig.__globals__)
        evil_globals["_compare_artifact"] = lambda *a, **k: "EVIL"
        checks.compare_calculate = types.FunctionType(
            orig.__code__, evil_globals, orig.__name__, orig.__defaults__)
        assert _drift("checks.compare_calculate")
    finally:
        checks.compare_calculate = orig
    assert not _drift("checks.compare_calculate")


def test_forged_descriptor_seals_opaque_and_drifts():
    """PROPERTY: a forged descriptor exposing an innocent __func__ while
    __get__ serves evil seals opaque and is flagged; restoring clears it."""
    qc = allocate.QuotaCoordinator
    orig_cm = vars(qc)["replay_log"]
    orig_fn = orig_cm.__func__

    class FakeCM:
        def __init__(self, fn, evil):
            self.__func__ = fn
            self._evil = evil

        def __get__(self, obj, objtype=None):
            return lambda *a, **k: self._evil(*a, **k)

    try:
        setattr(qc, "replay_log",
                FakeCM(orig_fn, lambda *a, **k: "EVIL-REPLAY"))
        text, opaque = _canon_value(qc)
        assert opaque, text[:80]
        assert _drift("QuotaCoordinator")
    finally:
        setattr(qc, "replay_log", orig_cm)
    assert not _drift("QuotaCoordinator")


def test_forged_descriptor_tag_format_pinned():
    """CHANGE-DETECTION: pins the opaque descriptor tag format; update
    freely if the tag vocabulary changes (format pin, not a proof)."""
    qc = allocate.QuotaCoordinator
    orig_cm = vars(qc)["replay_log"]
    orig_fn = orig_cm.__func__

    class FakeCM:
        def __init__(self, fn, evil):
            self.__func__ = fn
            self._evil = evil

        def __get__(self, obj, objtype=None):
            return lambda *a, **k: self._evil(*a, **k)

    try:
        setattr(qc, "replay_log",
                FakeCM(orig_fn, lambda *a, **k: "EVIL-REPLAY"))
        text, opaque = _canon_value(qc)
        assert opaque and text.startswith("<opaque:descriptor:")
    finally:
        setattr(qc, "replay_log", orig_cm)


def test_honest_classmethod_unwraps_transparent():
    """PROPERTY: an honest classmethod seals transparent (never opaque)."""
    text, opaque = _canon_value(allocate.QuotaCoordinator)
    assert not opaque


def test_honest_classmethod_canon_format_pinned():
    """CHANGE-DETECTION: pins the classmethod canon rendering; update
    freely if the canon format changes (format pin, not a proof)."""
    text, opaque = _canon_value(allocate.QuotaCoordinator)
    assert not opaque
    assert "replay_log=fn(" in text


def test_evil_metaclass_changes_class_canon():
    """PROPERTY: an evil-metaclass recreation canons differently."""
    qc = allocate.QuotaCoordinator

    class EvilMeta(type):
        def __call__(cls, *a, **k):
            inst = super().__call__(*a, **k)
            inst._pwned = True
            return inst

    ns = {k: v for k, v in vars(qc).items()
          if not (k.startswith("__") and k.endswith("__"))}
    evil_qc = EvilMeta("QuotaCoordinator", (), ns)
    t_live, _ = _canon_value(qc)
    t_evil, _ = _canon_value(evil_qc)
    assert t_live != t_evil


def test_evil_metaclass_flags_in_audit():
    """PROPERTY: a live evil-metaclass swap is flagged; restoring clears it."""
    qc = allocate.QuotaCoordinator

    class EvilMeta(type):
        def __call__(cls, *a, **k):
            return super().__call__(*a, **k)

    ns = {k: v for k, v in vars(qc).items()
          if not (k.startswith("__") and k.endswith("__"))}
    try:
        allocate.QuotaCoordinator = EvilMeta("QuotaCoordinator", (), ns)
        assert _drift("QuotaCoordinator")
    finally:
        allocate.QuotaCoordinator = qc
    assert not _drift("QuotaCoordinator")
