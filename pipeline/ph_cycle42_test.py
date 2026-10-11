"""PH cycle 42: J-021 t1-coherence blind spot — honest labeling.

t1-coherence verifies internal consistency only; it cannot detect
coherent fabrication (design-inherent). The fix is honest labeling, not
a stronger consistency check: every sealed T1 check record carries
verification_basis="consistency-only" so "T1 pass" cannot be misread as
truth-verification. DRIVER.md documents precisely what coherence CAN
catch (T2 non-pass, unbound checklist items, acceptance failures) vs
what it CANNOT (coherent falsehoods), with independent verification
sampling (spot re-execution) as the recommended follow-up.
"""

import sys
from hashlib import sha256
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))

from checks import check_t1_coherence  # noqa: E402


def _sha(s):
    return sha256(s.encode()).hexdigest()


def _kit(**kw):
    d = {"task_id": "t1-1", "tier": 1,
         "checklist": ["goal-1", "goal-2"],
         "tier2_refs": [{"check_id": "chk-aaa", "outcome": "pass"},
                        {"check_id": "chk-bbb", "outcome": "pass"}],
         "evidence_per_item": {"goal-1": [_sha("e1")],
                               "goal-2": [_sha("e2")]},
         "acceptance": {"checks": [{"field": "tests_green", "cmp": "eq",
                                    "value": True}]}}
    d.update(kw)
    return d


def _integrated():
    return {"task_id": "t1-1", "content": "final",
            "measured": {"tests_green": True}}


def test_t1_coherence_labels_verification_basis():
    """PROPERTY: honest basis labeling; the label is vocabulary"""
    r = check_t1_coherence(_kit(), _integrated())
    assert r.passed is True
    assert r.measured["verification_basis"] == "consistency-only"


def test_coherent_fabrication_passes_but_labeled():
    # J-021: a fully coherent fabrication (every checklist item bound,
    # all T2 refs pass, acceptance holds) PASSES -- the blind spot is
    # real -- but the sealed record honestly labels its basis so the
    # pass cannot be misread as truth-verification.
    """MIXED: fabrication passing documents the blind spot; labeling is a property"""
    r = check_t1_coherence(_kit(), _integrated())
    assert r.passed is True
    assert r.measured["verification_basis"] == "consistency-only"


def test_label_present_on_failure_too():
    """PROPERTY: label present on failure too"""
    kit = _kit(tier2_refs=[{"check_id": "chk-aaa", "outcome": "fail"}])
    r = check_t1_coherence(kit, _integrated())
    assert r.passed is False
    assert r.measured["verification_basis"] == "consistency-only"
