"""RED-TEAM CYCLE 5B — governor receipt verification edges.

Lane 5B vs compare_against_policy (checks.py region only). 0 provider
calls: genuine receipts are minted by compute/router.py decide() with an
injected quota snapshot + evaluation time (deterministic, no provider
contact); forgeries are sealed with compute/integrity.py seal() so attack
1's "valid envelope seal" premise is real, not mocked.
"""

import json
import os
import sys
from pathlib import Path

import pytest

_COMPUTE = Path(__file__).resolve().parent.parent
if str(_COMPUTE) not in sys.path:
    sys.path.insert(0, str(_COMPUTE))

from checks import (  # noqa: E402
    GOVERNOR_POLICY_VERSION,
    compare_against_policy,
)
from contracts import TaskFeatures  # noqa: E402
import integrity  # noqa: E402
import router  # noqa: E402


# ------------------------------------------------------------------ helpers

def _task(tid="t-5b"):
    return {"task_id": tid}


def _decision():
    return {"evidence_refs": ["f" * 64], "policy_ref": "pol-5b"}


def _oracle_verdict(ref):
    def oracle(task, decision):
        return {"verdict": True, "evidence_refs": ["seal-5b"],
                "measured": {"gates": 8},
                "governor_receipt_ref": ref}
    return oracle


def _genuine_receipt(task_id, path, policy_version=None):
    """Mint a genuine governor receipt via router.decide; seal it."""
    t = TaskFeatures(task_class="probe", extra={"task_id": task_id})
    r = router.decide(t, evaluation_time="2026-10-09T20:00:00Z",
                      resource_snapshot={"utilization": 0.1,
                                         "remaining_estimate": 100,
                                         "used": 5})
    if policy_version is not None:
        r = dict(r)
        r["policy_version"] = policy_version
    path.write_text(json.dumps(r, sort_keys=True))
    integrity.seal(path)
    return str(path), r


# ------------------------------------------------- attack 1: forged receipt

def test_genuine_receipt_passes(tmp_path):
    ref, receipt = _genuine_receipt("t-5b", tmp_path / "gov.json")
    r = compare_against_policy(_task(), _decision(),
                               oracle=_oracle_verdict(ref))
    assert r.passed is True
    assert r.measured["receipt_verified"] is True
    assert receipt["decision_hash"] in r.evidence_refs


def test_forged_receipt_wrong_task_fails(tmp_path):
    # Valid seal (sealed by integrity.seal), but bound to another task:
    # must fail — never pass on seal alone (C5B-001).
    ref, _ = _genuine_receipt("task-other", tmp_path / "forged.json")
    r = compare_against_policy(_task(), _decision(),
                               oracle=_oracle_verdict(ref))
    assert r.passed is False
    assert r.measured["reason"] == "receipt_task_mismatch"


def test_forged_receipt_tampered_fails(tmp_path):
    # Genuine receipt, sealed, then bytes rewritten (forged content):
    # seal mismatch -> fail (C5B-001).
    p = tmp_path / "tampered.json"
    _, receipt = _genuine_receipt("t-5b", p)
    receipt["task_id"] = "t-5b-forged"
    p.write_text(json.dumps(receipt, sort_keys=True))
    r = compare_against_policy(_task(), _decision(),
                               oracle=_oracle_verdict(str(p)))
    assert r.passed is False
    assert r.measured["reason"].startswith("receipt_seal_invalid")


def test_receipt_unsealed_fails(tmp_path):
    # Well-formed, bound, current-policy receipt but never sealed:
    # unverifiable citation fails closed (C5B-001).
    p = tmp_path / "unsealed.json"
    t = TaskFeatures(task_class="probe", extra={"task_id": "t-5b"})
    r0 = router.decide(t, evaluation_time="2026-10-09T20:00:00Z",
                       resource_snapshot={"utilization": 0.1,
                                          "remaining_estimate": 100,
                                          "used": 5})
    p.write_text(json.dumps(r0, sort_keys=True))
    r = compare_against_policy(_task(), _decision(),
                               oracle=_oracle_verdict(str(p)))
    assert r.passed is False
    assert r.measured["reason"].startswith("receipt_seal_invalid")


def test_ref_skipped_when_not_passing():
    # Receipt verification only gates authorization: a False verdict with
    # a garbage ref still just fails (no read attempted, no crash).
    r = compare_against_policy(
        _task(), _decision(),
        oracle=lambda t, d: {"verdict": False, "evidence_refs": [],
                             "measured": {},
                             "governor_receipt_ref": "/nonexistent"})
    assert r.passed is False


# ------------------------------------------------- attack 2: replay (gap R10)

def test_receipt_replay_same_task_passes(tmp_path):
    # A genuinely-issued receipt for task t-5b, presented again (run B),
    # verifies: receipts carry no run_id, so same-task cross-run replay is
    # UNDETECTABLE at this layer. Recorded as design gap R10, not patched.
    ref, _ = _genuine_receipt("t-5b", tmp_path / "runA.json")
    r = compare_against_policy(_task(), _decision(),
                               oracle=_oracle_verdict(ref))
    assert r.passed is True  # documents the gap: replay not detectable


# ------------------------------------------------- attack 3: policy version

def test_stale_policy_receipt_fails(tmp_path):
    # Receipt issued under gov-1.0, freshly sealed (valid seal): stale
    # policy must not authorize under gov-1.1.
    ref, _ = _genuine_receipt("t-5b", tmp_path / "stale.json",
                              policy_version="gov-1.0")
    r = compare_against_policy(_task(), _decision(),
                               oracle=_oracle_verdict(ref))
    assert r.passed is False
    assert r.measured["reason"] == "receipt_policy_stale"


def test_policy_version_pin():
    # CHANGE-DETECTION: pins gov-1.1 policy version; update freely on behavior change; never cite as proof
    # Single source of truth is router.POLICY_VERSION (TM-6); this pin
    # fails on drift.
    assert GOVERNOR_POLICY_VERSION == router.POLICY_VERSION == "gov-1.1"


# --------------------------------------- attack 4: malformed oracle verdicts

def test_oracle_none_fails():
    r = compare_against_policy(_task(), _decision(),
                               oracle=lambda t, d: None)
    assert r.passed is False
    assert r.measured["reason"] == "oracle_result_not_dict"


@pytest.mark.parametrize("bad", ["nope", 42, ["v"], True])
def test_oracle_nondict_fails(bad):
    r = compare_against_policy(_task(), _decision(),
                               oracle=lambda t, d: bad)
    assert r.passed is False
    assert r.measured["reason"] == "oracle_result_not_dict"


@pytest.mark.parametrize("bad", [1, "yes", 1.0, (True,)])
def test_oracle_truthy_verdict_fails(bad):
    # Truthy non-bool must never accidentally pass (C5B-003).
    def oracle(t, d):
        return {"verdict": bad, "evidence_refs": ["a"], "measured": {}}
    r = compare_against_policy(_task(), _decision(), oracle=oracle)
    assert r.passed is False
    assert r.measured["reason"] == "oracle_verdict_malformed"


def test_oracle_unknown_keys_fail():
    def oracle(t, d):
        return {"verdict": True, "evidence_refs": ["a"], "measured": {},
                "zzz": 1}
    r = compare_against_policy(_task(), _decision(), oracle=oracle)
    assert r.passed is False
    assert r.measured["reason"] == "oracle_unknown_keys"


@pytest.mark.parametrize("bad_refs", ["notalist", [123], [True], [""]])
def test_oracle_bad_refs_fail(bad_refs):
    def oracle(t, d):
        return {"verdict": True, "evidence_refs": bad_refs, "measured": {}}
    r = compare_against_policy(_task(), _decision(), oracle=oracle)
    assert r.passed is False
    assert r.measured["reason"] == "oracle_evidence_malformed"


@pytest.mark.parametrize("bad_m", ["x", [1]])
def test_oracle_bad_measured_fail(bad_m):
    def oracle(t, d):
        return {"verdict": True, "evidence_refs": ["a"], "measured": bad_m}
    r = compare_against_policy(_task(), _decision(), oracle=oracle)
    assert r.passed is False
    assert r.measured["reason"] == "oracle_measured_malformed"


@pytest.mark.parametrize("bad_v", [{"n": 2 ** 70}, {"f": float("inf")}])
def test_oracle_bad_measured_values_fail(bad_v):
    # Non-i64 ints / non-finite floats in measured used to raise ValueError
    # out of CheckResult; now a deterministic failed verdict (C5B-003).
    def oracle(t, d):
        return {"verdict": True, "evidence_refs": ["a"], "measured": bad_v}
    r = compare_against_policy(_task(), _decision(), oracle=oracle)
    assert r.passed is False
    assert r.measured["reason"] == "oracle_measured_malformed"


def test_oracle_pass_without_evidence_fails():
    def oracle(t, d):
        return {"verdict": True, "evidence_refs": [], "measured": {}}
    r = compare_against_policy(_task(), _decision(), oracle=oracle)
    assert r.passed is False
    assert r.measured["reason"] == "oracle_pass_without_evidence"


def test_oracle_empty_dict_unknown():
    # Documented accept: a well-formed but empty verdict declines to judge
    # -> unknown (INV-02), never an accidental pass.
    r = compare_against_policy(_task(), _decision(),
                               oracle=lambda t, d: {})
    assert r.passed is None


# ------------------------------------------------- attack 5: BaseException

def test_oracle_systemexit_converts():
    # Hostile oracle raising SystemExit must not exit the interpreter:
    # converted to a named failed CheckResult (C5B-002, C4A-002).
    def oracle(t, d):
        raise SystemExit(3)
    r = compare_against_policy(_task(), _decision(), oracle=oracle)
    assert r.passed is False
    assert r.measured["reason"] == "oracle_system_exit"


def test_oracle_keyboardinterrupt_reraises():
    # Record first, then re-raise: the operator interrupt still aborts,
    # but the failure record travels on the exception (C5B-002, C4A-002).
    def oracle(t, d):
        raise KeyboardInterrupt()
    with pytest.raises(KeyboardInterrupt) as ei:
        compare_against_policy(_task(), _decision(), oracle=oracle)
    notes = ei.value.__notes__
    assert any("recorded" in (n or "") for n in notes)


# ------------------------------------------------- attack 6: hostile ref paths

def test_receipt_ref_is_directory_fails(tmp_path):
    r = compare_against_policy(_task(), _decision(),
                               oracle=_oracle_verdict(str(tmp_path)))
    assert r.passed is False
    assert r.measured["reason"] == "receipt_not_regular_file"


@pytest.mark.skipif(os.geteuid() == 0, reason="root bypasses perms")
def test_receipt_ref_unreadable_fails(tmp_path):
    p = tmp_path / "noperm.json"
    p.write_text("{}")
    os.chmod(p, 0)
    r = compare_against_policy(_task(), _decision(),
                               oracle=_oracle_verdict(str(p)))
    assert r.passed is False
    assert r.measured["reason"].startswith("receipt_unreadable")


def test_receipt_ref_huge_sparse_fails(tmp_path):
    # 32MiB sparse file: instant to create, bounded read cuts at 1MiB —
    # no OOM, no hang (C5B-004).
    p = tmp_path / "huge.json"
    with open(p, "wb") as f:
        f.truncate(32 << 20)
    r = compare_against_policy(_task(), _decision(),
                               oracle=_oracle_verdict(str(p)))
    assert r.passed is False
    assert r.measured["reason"] == "receipt_too_large"


def test_receipt_ref_device_fails():
    # Infinite source (/dev/zero): the regular-file gate fails fast —
    # no hang (C5B-004).
    r = compare_against_policy(_task(), _decision(),
                               oracle=_oracle_verdict("/dev/zero"))
    assert r.passed is False
    assert r.measured["reason"] == "receipt_not_regular_file"


def test_receipt_ref_missing_fails():
    r = compare_against_policy(_task(), _decision(),
                               oracle=_oracle_verdict("/no/such/receipt.json"))
    assert r.passed is False
    assert r.measured["reason"] == "receipt_missing"


@pytest.mark.parametrize("bad_ref", [12345, ["x"], {"r": 1}])
def test_receipt_ref_nonstring_fails(bad_ref):
    r = compare_against_policy(_task(), _decision(),
                               oracle=_oracle_verdict(bad_ref))
    assert r.passed is False
    assert r.measured["reason"] == "receipt_ref_malformed"


def test_receipt_corrupt_json_fails(tmp_path):
    p = tmp_path / "corrupt.json"
    p.write_bytes(b"\x00\x01 not json \xff\xfe")
    r = compare_against_policy(_task(), _decision(),
                               oracle=_oracle_verdict(str(p)))
    assert r.passed is False
    assert r.measured["reason"].startswith("receipt_unparseable")


def test_receipt_wrong_schema_fails(tmp_path):
    p = tmp_path / "schema.json"
    p.write_text(json.dumps({"hello": "world"}))
    r = compare_against_policy(_task(), _decision(),
                               oracle=_oracle_verdict(str(p)))
    assert r.passed is False
    assert r.measured["reason"] == "receipt_schema:decision_id"
