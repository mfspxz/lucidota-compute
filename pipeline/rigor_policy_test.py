"""Tests for pipeline/rigor_policy.py + the falsification.append() gate.

Zack's rigor contract (rigor_policy.yaml, RIGOR-AUDIT.md R-1..R-12) as
machine rules. Test names kept under ~40 chars (secret-scrub gate).
"""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import falsification
import rigor_policy

# Class-identity note: falsification.py imports rigor_policy via
# ``from pipeline import rigor_policy`` when the package path resolves,
# which can be a DIFFERENT module object than a top-level
# ``import rigor_policy`` of the same file (pytest sys.path games).
# pytest.raises must catch the class falsification.append() actually
# raises, so reference the validator through the falsification module.
_rp = falsification._rigor_policy
RigorPolicyViolation = _rp.RigorPolicyViolation
validate_entry = _rp.validate_entry


def _tmp(p):
    return p / "fals.jsonl", p / "fals.wit.json"


def test_policy_file_loads():
    # CHANGE-DETECTION: pins policy file content; update freely on behavior change; never cite as proof
    pol = rigor_policy.load_policy()
    assert pol["verdicts"]["evidence"] == ["PROVEN", "DISPROVEN", "UNKNOWN"]
    assert pol["verdicts"]["work"] == ["DONE", "IN_FLIGHT", "QUEUED",
                                       "BLOCKED"]
    assert pol["fix_claims"]["default_scope"] == "INSTANCE_ONLY"
    assert pol["ledger"]["missing_checkpoint_verdict"] == "UNKNOWN"


def test_rejects_free_prose_status():
    with pytest.raises(RigorPolicyViolation):
        validate_entry({"status": "intake fail-closed HOLDS (UNVERIFIED)"})


def test_rejects_legacy_fixed_status():
    # "FIXED" is not a typed verdict; fix claims go via kind=fix-claim.
    with pytest.raises(RigorPolicyViolation):
        validate_entry({"claim_id": "X", "status": "FIXED"})


def test_accepts_typed_verdicts():
    e = validate_entry({"claim_id": "X", "evidence_verdict": "PROVEN",
                        "work_status": "DONE"})
    assert e["evidence_verdict"] == "PROVEN"


def test_fixclaim_needs_claim_id():
    with pytest.raises(RigorPolicyViolation):
        validate_entry({"kind": "fix-claim",
                        "evidence_ids": ["e1"]})


def test_fixclaim_needs_evidence_refs():
    with pytest.raises(RigorPolicyViolation):
        validate_entry({"kind": "fix-claim", "claim_id": "c1"})


def test_fixclaim_scope_defaults():
    e = validate_entry({"kind": "fix-claim", "claim_id": "c1",
                        "evidence_ids": ["proof-batch1.py"]})
    assert e["scope"] == "INSTANCE_ONLY"


def test_class_scope_needs_all_gates():
    with pytest.raises(RigorPolicyViolation):
        validate_entry({"kind": "fix-claim", "claim_id": "c1",
                        "evidence_ids": ["e"], "scope": "CLASS",
                        "class_closure_evidence": {"original_reproducer": "p"}})
    e = validate_entry({"kind": "fix-claim", "claim_id": "c1",
                        "evidence_ids": ["e"], "scope": "CLASS",
                        "class_closure_evidence": {
                            "original_reproducer": "p1",
                            "adversarial_variants": "p2",
                            "prior_bypass_corpus": "p3",
                            "independent_review": "p4"}})
    assert e["scope"] == "CLASS"


def test_supersede_needs_defeating_probe():
    with pytest.raises(RigorPolicyViolation):
        validate_entry({"kind": "claim-supersede", "claim_id": "c2",
                        "supersedes_claim_id": "c1"})
    e = validate_entry({"kind": "claim-supersede", "claim_id": "c2",
                        "supersedes_claim_id": "c1",
                        "defeating_probe_ref": "wave27/A1"})
    assert e["supersedes_claim_id"] == "c1"


def test_detector_needs_consumer_gate():
    with pytest.raises(RigorPolicyViolation):
        validate_entry({"kind": "detector", "claim_id": "d1"})
    with pytest.raises(RigorPolicyViolation):
        validate_entry({"kind": "detector", "claim_id": "d1",
                        "consumer": "checks.py"})
    e = validate_entry({"kind": "detector", "claim_id": "d1",
                        "consumer": "checks.py",
                        "enforcement_policy": "fail-closed rc=1",
                        "negative_test_ref": "t-neg"})
    assert e["consumer"] == "checks.py"


def test_unsigned_export_must_disclose():
    with pytest.raises(RigorPolicyViolation):
        validate_entry({"kind": "artifact-export", "claim_id": "a1"})
    e = validate_entry({"kind": "artifact-export", "claim_id": "a1",
                        "unsigned_disclosed": True})
    assert e["unsigned_disclosed"] is True


def test_chain_fields_rejected():
    with pytest.raises(RigorPolicyViolation):
        validate_entry({"claim_id": "X", "entry_hash": "forged"})


def test_integrity_unknown_no_checkpoint():
    assert rigor_policy.integrity_status(None) == "UNKNOWN"


def test_integrity_verified_on_match():
    assert rigor_policy.integrity_status(
        {"seq": 5, "head_hash": "ab", "matches_log": True}) == "VERIFIED"
    assert rigor_policy.integrity_status(
        {"seq": 5, "head_hash": "ab", "matches_log": False}) == "MISMATCH"


def test_append_gate_rejects(tmp_path):
    log, wit = _tmp(tmp_path)
    log.write_text("", encoding="utf-8")
    with pytest.raises(RigorPolicyViolation):
        falsification.append(log, {"claim_id": "BAD", "status": "FIXED"},
                             witness_path=wit)
    # Fail-closed: the rejected entry left no line in the log.
    assert log.read_text(encoding="utf-8") == ""


def test_append_accepts_plain_entry(tmp_path):
    # MIXED: plain entry accepted + typed (PROPERTY); seq==1 pin (CHANGE-DETECTION)
    log, wit = _tmp(tmp_path)
    log.write_text("", encoding="utf-8")
    sealed = falsification.append(log, {"claim_id": "OK-1"},
                                  witness_path=wit)
    assert sealed["seq"] == 1
    assert sealed["entry"]["claim_id"] == "OK-1"
    # Whatever the frozen-schema layer stamps, it must be policy-typed.
    st = sealed["entry"].get("status")
    if st is not None:
        assert st in ("PROVEN", "DISPROVEN", "UNKNOWN", "DONE",
                      "IN_FLIGHT", "QUEUED", "BLOCKED"), st
    assert falsification.verify(log, witness_path=wit) == []


def test_driver_warn_shapes_pass(tmp_path):
    # The two driver.py run-seal call sites must stay green through
    # the gate.
    log, wit = _tmp(tmp_path)
    log.write_text("", encoding="utf-8")
    falsification.append(log, {
        "claim_id": "check-warn/t1", "severity": "LOW",
        "kind": "check-warning",
        "summary": "warn-severity check failed without dead-lettering",
        "evidence": ["run_id=r1", "tier=3"]}, witness_path=wit)
    falsification.append(log, {
        "claim_id": "plan-warn/mixed-script", "severity": "LOW",
        "kind": "plan-warning", "summary": "mixed script",
        "evidence": ["run_id=r1"]}, witness_path=wit)
    assert falsification.verify(log, witness_path=wit) == []


def test_violation_is_valueerror(tmp_path, capsys):
    # The CLI path catches (ValueError, OSError): a policy rejection
    # must surface as rc=1, not a traceback.
    log, wit = _tmp(tmp_path)
    log.write_text("", encoding="utf-8")
    ef = tmp_path / "entry.json"
    ef.write_text(json.dumps({"claim_id": "X", "status": "FIXED"}))
    rc = falsification.main(["append", "--path", str(log),
                             "--witness", str(wit),
                             "--entry-file", str(ef)])
    assert rc == 1
    assert "append failed" in capsys.readouterr().err


def test_validate_does_not_mutate(tmp_path):
    src = {"kind": "fix-claim", "claim_id": "c1", "evidence_ids": ["e"]}
    validate_entry(src)
    assert "scope" not in src
