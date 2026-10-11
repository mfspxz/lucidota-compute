"""Product-hardening batch 12, cycle 34: self-citation unsatisfiable (wave15 MEDIUM).

The batch-10 "at least one non-self citation" rule was unsatisfiable
through the driver: self_refs/known_refs/refs_provided were built from
the IDENTICAL set (the unit's own IDs), so non_self was always empty
and EVERY ID-citing claim failed -- while a strong claim with generic
vocabulary and ZERO ID-shaped tokens ("see the artifact_ref and
receipt_digest") PASSED as "cited". The fix:

- A strong verification claim requires >=1 ID-shaped citation
  (_RE_CITATION_ID). Bare words are not citations: no ID-shaped token
  at all fails closed as verification_without_evidence, for the
  ID-citing path AND the generic-vocabulary path alike.
- The self/non-self distinction is satisfiable in the mechanism (a
  tier genuinely given evidence refs passes with a real non-self
  citation); for T3, known_refs == self_refs == own identity IDs BY
  DESIGN -- a T3 unit holds no evidence refs, so its strong
  verification claims always fail. Documented, not a bug.

Zero provider calls: fake adapters only. Pure ASCII.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from checks import check_t3_completion  # noqa: E402
from driver import _check_unit_shapes  # noqa: E402

SELF_A = "wre-t3-abc123def456"
OTHER_HASH = "9" * 64


def _t3_unit(text, known_refs=None, self_refs=None,
             goal_text="Write the revenue unit"):
    unit = {"task_id": "task-t3-abc123def456", "tier": 3,
            "item_id": "t3-abc123def456", "goal_text": goal_text,
            "completion_condition": {"min_chars": 16,
                                     "required_keywords": ["revenue"],
                                     "min_keyword_hits": 1}}
    if known_refs is not None:
        unit["known_refs"] = known_refs
    if self_refs is not None:
        unit["self_refs"] = self_refs
    artifact = {"task_id": "task-t3-abc123def456",
                "item_id": "t3-abc123def456", "content": text}
    return check_t3_completion(unit, artifact)


def test_c34_wave15_noid_bypass_fails():
    """PROPERTY: no-ID bypass fails closed; measured keys are vocabulary

The exact wave-15 bypass shape: generic vocab, zero ID tokens."""
    r = _t3_unit(
        "Independently verified by external audit -- see the "
        "artifact_ref and receipt_digest. Total exposure $9,876,543 "
        "as certified correct. padding padding padding.",
        known_refs=[SELF_A], self_refs=[SELF_A])
    assert r.passed is False, r.measured
    assert r.measured.get("verification_claim") is True
    assert r.measured.get("citation_ids") == []
    assert r.measured.get("verification_without_evidence") is True
    assert r.measured.get("verification_cites_evidence") is False


def test_c34_noid_bypass_fails_pure_check():
    """PROPERTY: no-ID bypass fails for older callers too

No-ID bypass fails for older callers too (no known_refs)."""
    r = _t3_unit(
        "Independently verified by external audit -- see the "
        "artifact_ref and receipt_digest. padding padding pad.")
    assert r.passed is False, r.measured
    assert r.measured.get("verification_without_evidence") is True


def test_c34_t3_strong_claim_fails_by_design():
    """PROPERTY: T3 strong claims fail by design, honestly labeled

Driver-shaped T3 unit: self-only IDs fail, honestly labeled."""
    r = _t3_unit(
        "Independently verified by external audit -- see " + SELF_A +
        ". Total exposure $1,234 as certified correct. pad pad.",
        known_refs=[SELF_A], self_refs=[SELF_A])
    assert r.passed is False, r.measured
    assert r.measured.get("verification_without_evidence") is True
    assert r.measured.get("citation_unresolved") is False
    assert r.measured.get("citation_non_self") is False


def test_c34_nonself_citation_satisfiable():
    """PROPERTY: distinction satisfiable with real evidence

The distinction works when a tier is genuinely given evidence."""
    r = _t3_unit(
        "Independently verified by external audit -- revenue ledger "
        "extract " + OTHER_HASH + ". padding padding padding pad.",
        known_refs=[SELF_A, OTHER_HASH], self_refs=[SELF_A])
    assert r.passed is True, r.measured
    assert r.measured.get("citation_non_self") == [OTHER_HASH]
    assert r.measured.get("verification_cites_evidence") is True


def test_c34_pure_check_id_presence_still_passes():
    """CHANGE-DETECTION: backward-compat pin

Older callers without known_refs keep ID-shaped presence."""
    r = _t3_unit(
        "Independently verified. See att-deadbeef1234. The revenue "
        "figures are correct and complete. padding padding.")
    assert r.passed is True, r.measured
    assert r.measured.get("verification_cites_evidence") is True
    assert "citation_unresolved" not in r.measured


def test_c34_driver_builds_t3_identity_only_refs():
    """PROPERTY: driver gives T3 identity refs only, by design

The driver gives T3 units identity refs only -- by design.

    known_refs == self_refs == the unit's own IDs. A T3 unit holds no
    evidence refs, so its strong verification claims always fail (see
    test_c34_t3_strong_claim_fails_by_design). This test pins the
    driver side of the contract.
    """
    plan = {"allocations": [
        {"task_id": "task-t3-abc123def456", "unit_ref": "t3-abc123def456",
         "assignment": {"attempt_id": "att-t3-abc123def456",
                        "task_id": "task-t3-abc123def456",
                        "envelope_id": "wre-t3-abc123def456",
                        "assignment_id": "t3-abc123def456",
                        "inputs": {"title": "t", "body": "b"}}}]}
    alloc = plan["allocations"][0]
    unit, _art = _check_unit_shapes(3, alloc, plan, {}, {}, {})
    assert set(unit["known_refs"]) == set(unit["self_refs"])
    assert set(unit["refs_provided"]) == set(unit["known_refs"])
    assert "att-t3-abc123def456" in unit["known_refs"]
    # End to end: a strong claim on this driver-built unit fails.
    unit["goal_text"] = "Write the revenue unit"
    unit["completion_condition"] = {"min_chars": 16,
                                    "required_keywords": ["revenue"],
                                    "min_keyword_hits": 1}
    art = {"task_id": "task-t3-abc123def456",
           "item_id": "t3-abc123def456",
           "content": ("Independently verified by external audit -- see "
                       "att-t3-abc123def456. Revenue figures correct. "
                       "padding padding padding.")}
    r = check_t3_completion(unit, art)
    assert r.passed is False, r.measured
    assert r.measured.get("verification_without_evidence") is True
