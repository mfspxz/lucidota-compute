"""PH cycle 60: wave-24 tripwire seeding + drift-cap forensics.

The mid-run tripwire point is hash-derived from run_id, uniform over
[1, total_allocs] -- the deterministic observable (total_allocs+1)//2
midpoint that handed the attacker the whole second half on a schedule
is gone. The drift evidence cap still seals at most 64 entries, but
truncation is severity-ranked: object-drift / opaque-type-drift /
origin-mismatch survive an object-added flood.
"""
import sys
from collections import Counter
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))

from code_snapshot import (  # noqa: E402
    _audit_live_modules,
    _drift_severity,
    _truncate_drift,
)
from driver import _tripwire_point  # noqa: E402
import checks  # noqa: E402


def test_tripwire_point_seeded_not_midpoint():
    """PROPERTY: the tripwire point is hash-derived and spread over the
    range -- the deterministic midpoint is gone."""
    n = 10
    pts = [_tripwire_point("run-%d" % i, n) for i in range(300)]
    assert all(1 <= p <= n for p in pts)
    assert len(set(pts)) >= 8  # spread across the range
    assert not all(p == (n + 1) // 2 for p in pts)  # not the old midpoint


def test_tripwire_point_stable_and_edged():
    """CHANGE-DETECTION: pins tripwire edge behavior (stable, None for
    n<=1); update freely if the edge contract changes."""
    assert _tripwire_point("run-abc", 10) == _tripwire_point("run-abc", 10)
    assert _tripwire_point("run-x", 1) is None
    assert _tripwire_point("run-x", 0) is None


def test_tripwire_point_uniformish():
    """PROPERTY: the tripwire point is approximately uniform (no starved
    bucket) -- the schedule carries no exploitable bias."""
    c = Counter(_tripwire_point("seed-%d" % i, 8) for i in range(400))
    assert len(c) == 8
    # no bucket starved: chi-ish sanity, each bucket >= half the mean
    mean = 400 / 8
    assert all(v >= mean / 2 for v in c.values()), sorted(c.items())


def test_drift_severity_ranking():
    """PROPERTY: severity ranking orders real drift above noise --
    object-drift / opaque-type-drift / origin-mismatch outrank
    object-added. The truncation cap depends on this order."""
    assert _drift_severity("object-drift:a.b") < \
        _drift_severity("object-added:a.c")
    assert _drift_severity("opaque-type-drift:a.b") < \
        _drift_severity("object-added:a.c")
    assert _drift_severity("origin-mismatch:a") < \
        _drift_severity("object-drift:a.b")


def test_truncate_drift_keeps_severe_entries():
    """PROPERTY: truncation caps the evidence and preserves severe
    entries -- a flood of noise never evicts real drift."""
    entries = (["object-added:flood_%03d" % i for i in range(70)]
               + ["object-drift:pipeline.checks.compare_calculate"])
    sealed = _truncate_drift(entries)
    assert len(sealed) == 64
    assert "object-drift:pipeline.checks.compare_calculate" in sealed


def test_object_added_flood_keeps_real_drift_in_audit():
    """PROPERTY: an object-added flood cannot evict the real drift entry
    from the sealed evidence."""
    added = []
    try:
        for i in range(70):
            name = "_ph60_flood_%03d" % i
            setattr(checks, name, object())
            added.append(name)
        orig = checks.compare_calculate
        checks.compare_calculate = lambda *a, **k: "EVIL"
        try:
            r = _audit_live_modules()
        finally:
            checks.compare_calculate = orig
        drift = r["drift"]
        assert len(drift) == 64
        assert any("compare_calculate" in d for d in drift), drift[:3]
    finally:
        for name in added:
            delattr(checks, name)
    assert not [d for d in _audit_live_modules()["drift"]
                if "compare_calculate" in d]
