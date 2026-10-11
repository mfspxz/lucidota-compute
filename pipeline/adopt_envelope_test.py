"""Adoption sprint 2026-10-10: receipt envelope export (in-toto/SLSA).

EXPORT ONLY -- the canonical seal stays lucidota-receipt/1. Proves the
export is well-formed, deterministic, dual-digested, carries the
signatureScheme discriminator, and never modifies the sealed receipt.
"""

import hashlib
import json
import shutil
from pathlib import Path

import pytest

from receipt_export import (
    BUILD_TYPE,
    INTOTO_STATEMENT_TYPE,
    SIGNATURE_SCHEME,
    SLSA_PREDICATE_TYPE,
    export_intoto_statement,
    write_export,
)

def _find_sealed_receipt():
    runs = Path(__file__).resolve().parent.parent / "runs"
    cands = sorted(runs.glob("*/run-receipt.json"), key=lambda p: p.stat().st_mtime)
    if not cands:
        raise FileNotFoundError("no sealed run-receipt.json under runs/")
    return cands[-1]


REAL_RECEIPT = _find_sealed_receipt()


def _receipt_copy(tmp_path):
    dst = tmp_path / "run-receipt.json"
    shutil.copy(REAL_RECEIPT, dst)
    return dst


def test_export_envelope_types():
    """PROPERTY: the export is a well-formed in-toto/SLSA statement."""
    receipt = json.loads(REAL_RECEIPT.read_text())
    stmt = export_intoto_statement(receipt)
    assert stmt["_type"] == INTOTO_STATEMENT_TYPE
    assert stmt["predicateType"] == SLSA_PREDICATE_TYPE
    assert stmt["predicate"]["buildDefinition"]["buildType"] == BUILD_TYPE


def test_export_signature_scheme_discriminator():
    """PROPERTY: the export carries the signatureScheme discriminator."""
    receipt = json.loads(REAL_RECEIPT.read_text())
    stmt = export_intoto_statement(receipt)
    params = stmt["predicate"]["buildDefinition"]["internalParameters"]
    assert params["signatureScheme"] == SIGNATURE_SCHEME == "ed25519"


def test_export_subjects_dual_digested():
    """PROPERTY: subjects carry dual digests that verify against recomputation."""
    receipt = json.loads(REAL_RECEIPT.read_text())
    stmt = export_intoto_statement(receipt)
    names = [s["name"] for s in stmt["subject"]]
    assert "work-order" in names
    assert "run-receipt.json" in names
    subj = [s for s in stmt["subject"] if s["name"] == "run-receipt.json"][0]
    assert set(subj["digest"]) == {"sha256", "blake2b-256"}
    canon = json.dumps(receipt, sort_keys=True,
                       separators=(",", ":")).encode()
    assert subj["digest"]["sha256"] == hashlib.sha256(canon).hexdigest()
    assert subj["digest"]["blake2b-256"] == hashlib.blake2b(
        canon, digest_size=32).hexdigest()


def test_export_code_ref_resolved_deps():
    """CHANGE-DETECTION: pins the internal resolved-dependency URI vocabulary."""
    receipt = json.loads(REAL_RECEIPT.read_text())
    stmt = export_intoto_statement(receipt)
    deps = stmt["predicate"]["buildDefinition"]["resolvedDependencies"]
    uris = [d["uri"] for d in deps]
    assert "pipeline-code-ref/import-time-tree" in uris


def test_export_bespoke_fields_preserved():
    """PROPERTY: the export loses nothing (bespoke fields round-trip)."""
    receipt = json.loads(REAL_RECEIPT.read_text())
    stmt = export_intoto_statement(receipt)
    custom = stmt["predicate"]["custom"]["lucidota-sched/1#run-receipt"]
    assert custom == receipt  # nothing lost in the export


def test_write_export_deterministic_and_nonmutating(tmp_path):
    """PROPERTY: export is deterministic and never mutates the sealed receipt."""
    rp = _receipt_copy(tmp_path)
    before = rp.read_bytes()
    out1 = write_export(rp)
    out2 = write_export(rp)
    assert rp.read_bytes() == before  # sealed receipt untouched
    assert out1.read_bytes() == out2.read_bytes()  # deterministic
    assert out1.name == "run-receipt.intoto.json"
    # output is valid JSON with the envelope
    stmt = json.loads(out1.read_text())
    assert stmt["_type"] == INTOTO_STATEMENT_TYPE


def test_export_rejects_non_dict():
    """CHANGE-DETECTION: pins the input-validation edge (non-dict rejected)."""
    with pytest.raises(ValueError):
        export_intoto_statement("not a dict")
