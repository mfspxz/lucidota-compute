"""Export sealed run receipts to standard attestation formats.

EXPORT ONLY. The canonical seal remains `lucidota-receipt/1` / the
`lucidota-sched/1#run-receipt` schema (house doctrine: no second envelope
format). This module produces an interop export:

  in-toto Statement v1 wrapping a SLSA provenance v1 predicate
  (buildType https://lucidota.dev/pipeline-run/v1)

Subjects carry BOTH sha256 (ecosystem interop) and blake2b-256 (house
standard) digests. `signatureScheme: "ed25519"` is emitted now as a
discriminator so a future hybrid ML-DSA migration needs no format break.

Deterministic, stdlib only. Never mutates the sealed receipt.

RIGOR R-8 (2026-10-10) / machine doctrine: this export is UNSIGNED.
It carries zero verification power beyond the sealed house receipt --
no signature, no keys, no Rekor anchor (cosign/Rekor queued behind
Zack's approval; appearance integrations are out of scope). The export
says so itself: ``verificationPower: "NONE"`` and ``signed: false``
in buildDefinition.internalParameters. Do not cite this file as
provenance; it is interop packaging.
"""

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

INTOTO_STATEMENT_TYPE = "https://in-toto.io/Statement/v1"
SLSA_PREDICATE_TYPE = "https://slsa.dev/provenance/v1"
BUILD_TYPE = "https://lucidota.dev/pipeline-run/v1"
SIGNATURE_SCHEME = "ed25519"
EXPORT_VERSION = "1"


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _blake2b_bytes(data: bytes) -> str:
    return hashlib.blake2b(data, digest_size=32).hexdigest()


def _canonical(obj: Any) -> bytes:
    # LCJ-1 (M5/M8a, 2026-11-20): ensure_ascii=False — raw UTF-8, matching
    # the Rust LCJ-1 canonicalizer (fed-interop u1). Recompute-verified:
    # all 238 stored run receipts are ASCII-only, so no stored export
    # digest changes. Floats in a receipt still break canonicalization
    # (LCJ-1 rejects floats) — callers must project floats first (M1 rule).
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def export_intoto_statement(receipt: Dict[str, Any],
                            run_dir: Optional[Path] = None) -> Dict[str, Any]:
    """Build the in-toto/SLSA export dict from a sealed run-receipt dict."""
    if not isinstance(receipt, dict):
        raise ValueError("receipt: dict required")

    subjects: List[Dict[str, Any]] = []

    # 1. the work order (content-addressed by the driver)
    wo_sha = receipt.get("work_order_sha256")
    if wo_sha:
        subjects.append({
            "name": "work-order",
            "digest": {"sha256": wo_sha},
        })

    # 2. materialized artifacts, dual-digested from disk when available
    materialized = receipt.get("materialized") or {}
    for name in materialized.get("copied") or []:
        digest: Dict[str, str] = {}
        if run_dir is not None:
            # copied artifacts land under the materialize target; best
            # effort locate: <run_dir>/artifacts/<name> then <run_dir>/<name>
            for cand in (run_dir / "artifacts" / name, run_dir / name):
                if cand.is_file():
                    blob = cand.read_bytes()
                    digest = {"sha256": _sha256_bytes(blob),
                              "blake2b-256": _blake2b_bytes(blob)}
                    break
        subjects.append({"name": name, "digest": digest})

    # 3. the sealed receipt itself (self-describing export)
    subjects.append({
        "name": "run-receipt.json",
        "digest": {
            "sha256": _sha256_bytes(_canonical(receipt)),
            "blake2b-256": _blake2b_bytes(_canonical(receipt)),
        },
    })

    code_ref = receipt.get("pipeline_code_ref") or {}
    resolved_deps = []
    if code_ref.get("import_time_tree_sha256"):
        resolved_deps.append({
            "uri": "pipeline-code-ref/import-time-tree",
            "digest": {"blake2b-256": code_ref["import_time_tree_sha256"]},
        })
    if code_ref.get("tree_sha256") and code_ref.get("tree_sha256") != code_ref.get("import_time_tree_sha256"):
        resolved_deps.append({
            "uri": "pipeline-code-ref/seal-time-tree",
            "digest": {"blake2b-256": code_ref["tree_sha256"]},
        })

    seal = receipt.get("seal") or {}
    predicate = {
        "buildDefinition": {
            "buildType": BUILD_TYPE,
            "resolvedDependencies": resolved_deps,
            "internalParameters": {
                "signatureScheme": SIGNATURE_SCHEME,
                "exportVersion": EXPORT_VERSION,
                # RIGOR R-8: honestly-unsigned export. verificationPower
                # NONE -- this file proves nothing a reader cannot prove
                # from the sealed receipt; it is interop packaging.
                "signed": False,
                "verificationPower": "NONE",
                "mode": receipt.get("mode"),
                "codeRefDrifted": receipt.get("code_ref_drifted"),
                "sealChainHead": seal.get("chain_head"),
                "sealKeyed": seal.get("keyed"),
            },
        },
        "runDetails": {
            "builder": {"id": "lucidota-pipeline/driver"},
            "metadata": {
                "invocationId": receipt.get("run_id"),
                "startedOn": receipt.get("started_at"),
                "finishedOn": receipt.get("finished_at"),
            },
        },
        # Bespoke fields ride along under a namespaced key: nothing lost.
        "custom": {"lucidota-sched/1#run-receipt": receipt},
    }

    return {
        "_type": INTOTO_STATEMENT_TYPE,
        "predicateType": SLSA_PREDICATE_TYPE,
        "subject": subjects,
        "predicate": predicate,
    }


def write_export(run_receipt_path: Path) -> Path:
    """Read a sealed run-receipt.json, write run-receipt.intoto.json beside it.

    Returns the export path. The sealed receipt is never modified.
    """
    run_receipt_path = Path(run_receipt_path)
    receipt = json.loads(run_receipt_path.read_text(encoding="utf-8"))
    statement = export_intoto_statement(receipt, run_dir=run_receipt_path.parent)
    out = run_receipt_path.with_name("run-receipt.intoto.json")
    out.write_text(json.dumps(statement, indent=2, sort_keys=True) + "\n",
                   encoding="utf-8")
    return out
