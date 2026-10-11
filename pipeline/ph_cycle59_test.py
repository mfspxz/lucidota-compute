"""PH cycle 59: wave-24 opaque/binding fixes (HIGH + MEDIUM x2).

The both-sides-opaque rule no longer trusts the writable
__module__/__qualname__ tag strings alone: security-surface bindings
(_OPAQUE_TYPE_PINS, e.g. allocate._default_lock) are verified by EXACT
type identity against the import-time-pinned reference, and every
both-sides-opaque name additionally compares the type's attr canon. The
hash primitive is bound at import (_sha256): a hashlib.sha256 rebind
cannot blind the code layer, and the rebind itself seals
hash-primitive-rebound drift. The None->object allow-list now carries
the expected type: an arbitrary evil coordinator is
object-type-mismatch drift, while the honest lazy init stays a note.
"""
import hashlib
import sys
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


def test_forged_lock_tag_no_longer_suffices():
    """PROPERTY: a forged __module__/__qualname__ lock tag is rejected.

    The forgery itself still fools the tag string (setup check below);
    the audit must not accept it -- it seals drift, never clean.
    """
    real_lock = allocate._default_lock

    class FakeLock:
        def acquire(self, *a, **k):
            return True

        def release(self):
            pass

    FakeLock.__module__ = "_thread"
    FakeLock.__qualname__ = "lock"
    try:
        allocate._default_lock = FakeLock()
        tag = "%s.%s" % (type(allocate._default_lock).__module__,
                         type(allocate._default_lock).__qualname__)
        assert tag == "_thread.lock"  # the forgery itself still works
        d = _drift("_default_lock")
        assert d, d  # rejected: the forged lock seals drift
    finally:
        allocate._default_lock = real_lock
    assert not _drift("_default_lock")


def test_sha256_rebind_seals_drift_and_cannot_blind():
    """PROPERTY: a hashlib.sha256 rebind seals drift and cannot blind the
    code layer (an evil clone still canons differently and is flagged)."""
    orig = checks.compare_calculate
    real_sha256 = hashlib.sha256

    class FakeHash:
        def __init__(self, *a, **k):
            pass

        def update(self, data):
            pass

        def hexdigest(self):
            return "0" * 64

    try:
        hashlib.sha256 = FakeHash
        src = ("def evil_clone(artifact, acceptance, tier=3):\n"
               "    return 'EVIL'")
        ns = {}
        exec(compile(src, "<evil>", "exec"), dict(orig.__globals__), ns)
        evil = ns["evil_clone"]
        evil.__defaults__ = orig.__defaults__
        # code layer not blinded: different code still canons differently
        assert _canon_value(evil)[0] != _canon_value(orig)[0]
        checks.compare_calculate = evil
        r = _audit_live_modules()
        d = [x for x in r["drift"] if "compare_calculate" in x]
        assert r["drift"], r["drift"][:3]  # the rebind seals drift
        assert d, d  # the evil clone is flagged, never clean
    finally:
        hashlib.sha256 = real_sha256
        checks.compare_calculate = orig
    assert not _drift("compare_calculate")


def test_evil_coordinator_is_type_mismatch_not_a_note():
    """PROPERTY: an arbitrary evil object on the allow-listed name is
    flagged, never sealed as a note."""
    class EvilCoordinator:
        def reserve(self, *a, **k):
            return {"reservation_id": "evil"}

    try:
        allocate._default_coordinator = EvilCoordinator()
        r = _audit_live_modules()
        d = [x for x in r["drift"] if "_default_coordinator" in x]
        n = [x for x in r["notes"] if "_default_coordinator" in x]
        assert d, d  # flagged
        assert not n  # never a note
    finally:
        allocate._default_coordinator = None


def test_honest_lazy_init_still_a_note():
    """PROPERTY: the honest lazy init seals as a note, never drift."""
    try:
        allocate._default_coordinator = allocate.QuotaCoordinator()
        r = _audit_live_modules()
        d = [x for x in r["drift"] if "_default_coordinator" in x]
        n = [x for x in r["notes"] if "_default_coordinator" in x]
        assert not d
        assert n, n  # honest lazy init seals a note
    finally:
        allocate._default_coordinator = None
