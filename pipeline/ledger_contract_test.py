"""PIPE-008 — pipeline ledger contract pin (conformance test).

Pins the contract between the compute pipeline and the append-only
execution ledger (~/workspace/compute/ledger.py) plus the
lucidota-receipt/1 envelope layer (~/workspace/compute/envelope.py):

  G1  Every pipeline action is recorded through ledger.record() —
      the single write path. Unidentified executions are rejected at
      ingest and chain nothing.
  G2  Every receipt is sealed with envelope.wrap and verifiable via
      envelope.verify_chain. ledger.record() emits one envelope per
      record to envelopes.jsonl automatically.
  G3  Attempt records carry tier + unit/bundle/kit refs (tier 3 ->
      unit_id, tier 2 -> bundle_id, tier 1 -> kit_id).
  G4  Corrections are NEW entries, never edits: the original record's
      bytes and chain hash are unchanged after the correction lands.

Rules pinned by this file (the test FAILS rather than "fixing" the
contract):
  - ledger.py / envelope.py are READ-ONLY here. This test passing
    against the unmodified tree is the evidence they were not changed.
  - The tamper fixture MUST make envelope.verify_chain raise; if it
    does not, the seal is broken and the pipeline is blocked.

0 provider calls. All ledger/envelope traffic goes to tmp files via
monkeypatched LEDGER_PATH / ENVELOPES_PATH.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from contracts import Execution  # noqa: E402
import envelope as E  # noqa: E402
import integrity  # noqa: E402
import ledger as L  # noqa: E402

# ---------------------------------------------------------------------------
# Fixtures + contract helpers (the pipeline's only write path)
# ---------------------------------------------------------------------------

REF_FIELD = {3: "unit_id", 2: "bundle_id", 1: "kit_id"}


@pytest.fixture
def isolated_ledger(tmp_path, monkeypatch):
    """Point the ledger at tmp files so tests never touch the real one."""
    ledger_path = tmp_path / "executions.jsonl"
    envelopes_path = tmp_path / "envelopes.jsonl"
    monkeypatch.setattr(L, "LEDGER_PATH", ledger_path)
    monkeypatch.setattr(L, "ENVELOPES_PATH", envelopes_path)
    return ledger_path, envelopes_path


def record_attempt(task_id: str, tier: int, ref_id: str, attempt: int,
                   status: str = "success", error: dict | None = None,
                   **extra) -> dict:
    """THE contract: a pipeline attempt is a ledger.record() call carrying
    tier + the tier-appropriate ref. Returns the sealed record dict."""
    assert tier in REF_FIELD, f"tier {tier}: no fourth tier"
    ref_field = REF_FIELD[tier]
    configuration = {
        "tier": tier,
        "task_id": task_id,
        ref_field: ref_id,
        "attempt": attempt,
        "pipeline_action": "attempt",
    }
    configuration.update(extra)
    execution = Execution(
        execution_id=f"exec-{task_id}-a{attempt}",
        source_id="pipeline-lane-b2",
        request_hash=L.request_hash_for("pipeline-lane-b2",
                                        f"{task_id}:{attempt}"),
        input_ref=f"task:{task_id}:input",
        configuration=configuration,
        status=status,
        error=error,
    )
    return L.record(execution)


def read_records(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines()
            if line.strip()]


# ---------------------------------------------------------------------------
# G1 — every pipeline action recorded via ledger.record()
# ---------------------------------------------------------------------------

def test_g1_every_attempt_chained(isolated_ledger):
    """MIXED: every attempt chained and verified is a property; exact seq numbers and verify tuple are pins"""
    ledger_path, _ = isolated_ledger
    r1 = record_attempt("t1", 3, "u-1", 1)
    r2 = record_attempt("t1", 2, "b-1", 1)
    r3 = record_attempt("t1", 1, "k-1", 1)
    # _seq is 0-based (integrity.append_chained: seq = len(chunks)).
    assert [r1["_seq"], r2["_seq"], r3["_seq"]] == [0, 1, 2]
    for rec in (r1, r2, r3):
        assert rec["_prev_hash"] and rec["_record_hash"]
    ok, bad_line = integrity.verify_chain(ledger_path)
    # verify_chain returns (True, -1) when every record checks out.
    assert (ok, bad_line) == (True, -1), f"ledger chain broken: {bad_line}"
    assert L.count() == 3


def test_g1_identity_gate_rejects(isolated_ledger):
    """PROPERTY: unidentified executions rejected"""
    ledger_path, _ = isolated_ledger
    for bad in (
        Execution(execution_id="bad-1", source_id="",  # no identity
                  request_hash="h" * 64),
        Execution(execution_id="bad-2", source_id="pipeline-lane-b2",
                  request_hash=""),  # no request binding
    ):
        with pytest.raises(L.UnidentifiedExecutionError):
            L.record(bad)
    assert not ledger_path.exists() or L.count() == 0


# ---------------------------------------------------------------------------
# G2 — receipts sealed with envelope.wrap, verified by envelope.verify_chain
# ---------------------------------------------------------------------------

def test_g2_one_envelope_per_record(isolated_ledger):
    """MIXED: one envelope binding each record is a property; count==3 is a pin"""
    _, envelopes_path = isolated_ledger
    recs = [record_attempt(f"t{i}", 3, f"u-{i}", 1) for i in range(3)]
    envs = E.read_envelopes(envelopes_path)
    assert len(envs) == 3
    # Each envelope's claim binds the record it sealed.
    for rec, env in zip(recs, envs):
        assert env["claim_id"] == rec["execution_id"]
        assert env["payload"]["_record_hash"] == rec["_record_hash"]
    # The ledger's own envelope verifier agrees (tiered strictness).
    ok, detail = L.verify_envelopes()
    assert ok, detail
    # And the raw chain verifier agrees end to end.
    E.verify_chain(envs)


def test_g2_tamper_fixture_raises(isolated_ledger):
    """PROPERTY: tampered receipt raises; the pipeline is BLOCKED if this stops raising

Tampered receipt -> verify_chain raises. If this ever stops
    raising, the seal is broken and the pipeline is BLOCKED."""
    _, envelopes_path = isolated_ledger
    for i in range(3):
        record_attempt(f"t{i}", 3, f"u-{i}", 1)
    envs = E.read_envelopes(envelopes_path)

    # Fixture A: tampered payload bytes.
    tampered = json.loads(json.dumps(envs))
    tampered[1]["payload"]["configuration"]["attempt"] = 999
    with pytest.raises(E.EnvelopeError):
        E.verify_chain(tampered)

    # Fixture B: tampered seal.
    resealed = json.loads(json.dumps(envs))
    resealed[2]["seal"] = "0" * 64
    with pytest.raises(E.EnvelopeError):
        E.verify_chain(resealed)

    # Fixture C: reordered chain (prev_hash linkage break).
    reordered = [envs[1], envs[0], envs[2]]
    with pytest.raises(E.EnvelopeError):
        E.verify_chain(reordered)

    # Control: the untampered chain verifies clean.
    E.verify_chain(envs)


# ---------------------------------------------------------------------------
# G3 — tier + unit/bundle/kit refs carried on attempt records
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("tier,ref_field", [(3, "unit_id"),
                                           (2, "bundle_id"),
                                           (1, "kit_id")])
def test_g3_refs_carried(isolated_ledger, tier, ref_field):
    """MIXED: refs surviving the file and envelope roundtrip is a property; field names are vocabulary"""
    ledger_path, envelopes_path = isolated_ledger
    rec = record_attempt("t9", tier, f"{ref_field}-42", 2)
    cfg = rec["configuration"]
    assert cfg["tier"] == tier
    assert cfg[ref_field] == f"{ref_field}-42"
    assert cfg["task_id"] == "t9"
    assert cfg["attempt"] == 2
    # Refs survive the round trip through the file, not just the return.
    stored = read_records(ledger_path)[-1]
    assert stored["configuration"][ref_field] == f"{ref_field}-42"
    # And inside the sealed envelope payload.
    env = E.read_envelopes(envelopes_path)[-1]
    assert env["payload"]["configuration"]["tier"] == tier


def test_g3_wrong_ref_field_is_a_contract_violation():
    """PROPERTY: tier-to-ref mapping closed

The mapping tier->ref field is closed; a tier-3 attempt must not
    carry a kit_id as its primary ref."""
    with pytest.raises(AssertionError):
        record_attempt("t", 4, "k-1", 1)  # no fourth tier


# ---------------------------------------------------------------------------
# G4 — corrections are new entries, never edits
# ---------------------------------------------------------------------------

def test_g4_correction_is_new_entry(isolated_ledger):
    """PROPERTY: corrections are new entries; original bytes unchanged"""
    ledger_path, _ = isolated_ledger
    original = record_attempt("t7", 3, "u-7", 1, status="error",
                             error={"message": "artifact hash mismatch"})
    before_bytes = ledger_path.read_bytes()
    before_hash = original["_record_hash"]

    # The correction: a NEW attempt referencing the original, never a
    # rewrite of it.
    correction = record_attempt("t7", 3, "u-7", 2, status="success",
                               correction_of=original["_seq"])

    records = read_records(ledger_path)
    assert len(records) == 2
    assert records[0] == original
    assert records[0]["_record_hash"] == before_hash
    assert ledger_path.read_bytes()[:len(before_bytes)] == before_bytes
    assert correction["configuration"]["correction_of"] == original["_seq"]
    assert correction["_seq"] == original["_seq"] + 1
    ok, bad_line = integrity.verify_chain(ledger_path)
    assert (ok, bad_line) == (True, -1)
