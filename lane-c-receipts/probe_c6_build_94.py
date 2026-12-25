#!/usr/bin/env python3
"""C6 BUILD integration probe: 94 usable slots (snapshot at dispatch).
No NIM fired; reads quarantine + staged prompts + ledger + live source only.
Rechecked: BUILD usable distinct was 120 = 26 already integrated + 94 new
queued-existing at dispatch; firing lane added 5 more usable (C6-R091,
R093-R096) during integration - out of this 94 scope, not integrated here.
Binding per slot by job id: ledger source_job/row/owner, calls.csv
registry_row/full_registry_id/kind, binding-manifest registry_row +
bound_request_sha256 (recomputed over staged bytes), staged prompt Job ID +
Registry identity (row/registry_id/owner/canonical_name), content
job_id/registry_id. All 94 contents parse as JSON; 86 CUSTODY_BLOCKED +
8 PROPOSAL; 5 candidate_patches all corrupt as supplied (git apply --check
fails, pinned, none applied). Claim citations resolve with in-range spans
except pinned metadata citations (R024/R027/R054/R067) and R046 span past
EOF (patch lines). Adjudication vs full local source: negative-control /
mechanism anchor present in current owner source (presence, not acceptance
proof; residual UNKNOWN recorded). Excerpt-bound CUSTODY_BLOCKED refuted by
full source = DISPROVEN integrated; operator/custody/compile/live/spec/
non-git prerequisites = integrated-blocker-receipt with exact blocker.
Usage: probe_c6_build_94.py [--self-test]
"""
import csv, hashlib, json, re, subprocess, sys, tempfile, os
from collections import Counter
from pathlib import Path
W = Path.home() / "workspace"
THIRD = W / "nim-third-1000-2026-12-24"
# call_id -> [adjudication, status, anchor_file, anchor, blocker_or_residual, name, job]
T = {
 "C6-R005": [
  "PROVEN",
  "integrated-blocker-receipt",
  "organelles/crates/ref-keystore/src/keystore.rs",
  "malformed_nonce_length_errors_instead_of_panicking",
  "operator gate: Zack key-custody/rotation decision for production keystore",
  "Keystore (Ed25519 seeds, Argon2id+XChaCha20-Poly1305 at rest, AAD-bound entries)",
  "LUC-NIM-1000-0342"
 ],
 "C6-R006": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/claim-reconciler/src/lib.rs",
  "self_attestation_refused_per_caller_then_granted_with_attest_grant",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Claim Reconciler (append-only defeat/supersession book)",
  "LUC-NIM-1000-0395"
 ],
 "C6-R010": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/organelle-equivalence/src/lib.rs",
  "typed_matrix_rejects_missing_receipts_without_replaying_calls",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Equivalence harness (multi-surface differential: host vs MCP vs REST vs unix, receipt-payload comparison)",
  "LUC-NIM-1000-0338"
 ],
 "C6-R013": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/surface-unix/src/lib.rs",
  "caller_supplied_capabilities_rejected",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Unix-socket surface (deny_unknown_fields wire protocol)",
  "LUC-NIM-1000-0337"
 ],
 "C6-R014": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/ref-policy-gate/src/lib.rs",
  "signed_revision_admission_and_tamper_denial",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Policy gate (caller-supplied policy data, no presets by doctrine)",
  "LUC-NIM-1000-0333"
 ],
 "C6-R015": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/ref-payout-split/src/lib.rs",
  "jsonl_round_trip_and_tamper_refusal",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Payout split (exact integer split + append-only verified ledger; real payouts refused by construction)",
  "LUC-NIM-1000-0409"
 ],
 "C6-R016": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/ref-device-discovery/src/lib.rs",
  "sign_and_verify_roundtrip_and_tamper_detection",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Device discovery + signed compute advertisement",
  "LUC-NIM-1000-0410"
 ],
 "C6-R017": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/ref-gtfs-rt-decode/src/lib.rs",
  "decode_rejects_bad_hex",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "GTFS-RT decode (byte-parity Rust port of production JS)",
  "LUC-NIM-1000-0411"
 ],
 "C6-R020": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/ref-breaker-quota/src/lib.rs",
  "half_open_probe_failure_reopens_with_escalated_cooldown",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Breaker + quota (no presets; atomic check-and-consume; replay-deterministic trace)",
  "LUC-NIM-1000-0396"
 ],
 "C6-R021": [
  "PROVEN",
  "integrated-blocker-receipt",
  "organelles/crates/ref-credential-broker/src/lib.rs",
  "unprovisioned_organelle_fails_closed",
  "operator gate: Zack key-custody decision for production credentials behind broker",
  "Credential broker (header-only secret placement, scoped single-purpose grants, caller-bearing receipts)",
  "LUC-NIM-1000-0343"
 ],
 "C6-R022": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/ref-cf-storage/src/lib.rs",
  "transport_failure_is_transport_variant",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Cloudflare storage face (KV/D1/R2/Queue over REST v4 + wasm bindings; credentials injected, never read)",
  "LUC-NIM-1000-0397"
 ],
 "C6-R023": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/ref-edge-worker-shell/src/lib.rs",
  "unauthenticated_request_is_rejected_before_any_handler_runs",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Edge worker shell (gate-before-routing, fail-closed secret gate, timing-safe compare)",
  "LUC-NIM-1000-0398"
 ],
 "C6-R024": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/ref-https-transport/src/lib.rs",
  "header_crlf_and_truncation_are_unignorable",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "HTTPS transport (one trait, native ureq+rustls / wasm fetch; any HTTP status is data)",
  "LUC-NIM-1000-0399"
 ],
 "C6-R025": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/ref-graph-store/src/lib.rs",
  "unknown_stays_unknown_in_every_query_shape",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Graph store (ternary assertions, temporal validity, byte-identical memory/SQLite backends)",
  "LUC-NIM-1000-0412"
 ],
 "C6-R026": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/ref-code-graph-parse/src/lib.rs",
  "config_has_no_default_and_rejects_empty",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Code graph parse (syn-only Rust parser emitting graph-store assertions)",
  "LUC-NIM-1000-0413"
 ],
 "C6-R027": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/ref-template-engine/src/engine.rs",
  "find_top_level_in",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Template engine (Jinja2 subset, byte-identical harvest from Regulator Router)",
  "LUC-NIM-1000-0414"
 ],
 "C6-R028": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/ref-mem0-client/src/lib.rs",
  "add_and_delete_without_capability_denied_and_nothing_sent",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Mem0 client (version is caller data; add returns PENDING events, not memories)",
  "LUC-NIM-1000-0415"
 ],
 "C6-R029": [
  "PROVEN",
  "integrated-blocker-receipt",
  "organelles/crates/ref-contracts-vm/src/contracts_vm.rs",
  "initial_state",
  "kernel_signature_valid is caller-asserted; production wiring must earn it via ref-verified-context",
  "Contracts VM (Bitcoin-Script-lineage predicate VM, ~35 opcodes, no loops, fixed gas)",
  "LUC-NIM-1000-0400"
 ],
 "C6-R031": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/ref-evidence-gate/src/forged/evidence_gate.rs",
  "gate_blocks_unknown_status_and_unrecognized_schema",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Evidence gate (claim/status classification, case-sensitive by design; no signing in crate)",
  "LUC-NIM-1000-0401"
 ],
 "C6-R032": [
  "PROVEN",
  "integrated-blocker-receipt",
  "organelles/crates/ref-epistemic-gate/tests/gate_receipt_signing.rs",
  "foreign_gate_receipt_is_rejected",
  "operator gate: Zack ontology decision (GO-50/D-25/CO-25 semantics)",
  "Epistemic gate / Oracle (signed receipts; promotion counts only own-key receipts)",
  "LUC-NIM-1000-0402"
 ],
 "C6-R033": [
  "PROVEN",
  "integrated-blocker-receipt",
  "organelles/crates/ref-ontology-terms/src/ontology.rs",
  "unknown_none",
  "operator gate: Zack ontology decision; term content unchanged by lane",
  "Ontology terms (GO-50 canonical valence + 50-term bootstrap; O-25/C-25 UNIMPLEMENTED)",
  "LUC-NIM-1000-0403"
 ],
 "C6-R035": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/ref-typed-commit/src/lib.rs",
  "commit_without_capability_denied",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Typed commit (content-addressed commit ids; in-memory only)",
  "LUC-NIM-1000-0405"
 ],
 "C6-R037": [
  "PROVEN",
  "integrated",
  "organelles/crates/ref-text-transform/src/lib.rs",
  "bad_mode_rejected_by_schema",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; candidate_patch corrupt as supplied (git apply --check fails), not applied - existing negative-control anchor verified instead",
  "Small ref organelles (uniform: organelle()->Arc<dyn Organelle>, 2-char codon, ops via handle, in-file tests over real Host)",
  "LUC-NIM-1000-0406"
 ],
 "C6-R038": [
  "PROVEN",
  "integrated",
  "lucidota-core/src/fleet.rs",
  "startup_deadline_flags_blocked_startup_despite_fresh_heartbeats",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Fleet supervisor fencing (incarnation epoch token)",
  "LUC-NIM-1000-0346"
 ],
 "C6-R039": [
  "PROVEN",
  "integrated",
  "lucidota-core/src/gate.rs",
  "verified_true_unresolvable_pointer_stays_unknown",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Claim gate (trinary verdict; trusts caller-set verified flag by design)",
  "LUC-NIM-1000-0347"
 ],
 "C6-R040": [
  "DISPROVEN",
  "integrated",
  "lucidota-core/src/correction.rs",
  "tampered_prev_link_breaks_chain",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Correction store (append-only hash-chained JSONL)",
  "LUC-NIM-1000-0348"
 ],
 "C6-R041": [
  "PROVEN",
  "integrated",
  "lucidota-core/src/receipt.rs",
  "blank_evidence_refuses_handoff",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; candidate_patch corrupt as supplied (git apply --check fails), not applied - existing negative-control anchor verified instead",
  "Audit handoff (honestly unsigned)",
  "LUC-NIM-1000-0349"
 ],
 "C6-R043": [
  "DISPROVEN",
  "integrated",
  "proof-ledger/rs/src/envelope.rs",
  "malformed_prev_hash_rejected_at_wrap",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "PL envelope signing (lucidota-receipt/1, HMAC-SHA256, algorithm-agile)",
  "LUC-NIM-1000-0358"
 ],
 "C6-R044": [
  "DISPROVEN",
  "integrated",
  "proof-ledger/rs/src/canon.rs",
  "u64_beyond_i64_rejected",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "PL canonical JSON (canonicalization #1; floats rejected, i64-bounded)",
  "LUC-NIM-1000-0359"
 ],
 "C6-R045": [
  "DISPROVEN",
  "integrated",
  "proof-ledger/rs/src/bundle.rs",
  "bundle_lied_record_count_rejected",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "PL claim fold + audit gates + proof bundles (unsigned)",
  "LUC-NIM-1000-0360"
 ],
 "C6-R046": [
  "PROVEN",
  "integrated",
  "proof-ledger/rs/src/projection.rs",
  "replay_isolates_malformed_records",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; candidate_patch corrupt as supplied (git apply --check fails), not applied - existing negative-control anchor verified instead",
  "PL projection (RFC 6902 patch engine; unsigned continuity checkpoint)",
  "LUC-NIM-1000-0361"
 ],
 "C6-R047": [
  "DISPROVEN",
  "integrated",
  "proof-ledger/rs/src/wsign.rs",
  "guard_repairs_missing_trailing_newline",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "PL wsign (wsig1 Ed25519 manifest signing)",
  "LUC-NIM-1000-0362"
 ],
 "C6-R048": [
  "DISPROVEN",
  "integrated",
  "proof-ledger/rs/src/organelle.rs",
  "registers_and_runs_full_lifecycle_with_receipts",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "PL organelle (codon pl, 14 ops, valence Candidate)",
  "LUC-NIM-1000-0363"
 ],
 "C6-R052": [
  "DISPROVEN",
  "integrated",
  "dispatch-fabric/crates/fabric-driver/src/driver.rs",
  "cross_workspace_plant_after_gate_revokes_acceptance",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Fabric driver loop (waves, workspaces, verifier gating; claimed verdict deliberately ignored in verifier mode)",
  "LUC-NIM-1000-0364"
 ],
 "C6-R053": [
  "DISPROVEN",
  "integrated",
  "dispatch-fabric/crates/fabric-adapters/src/errors.rs",
  "truncation_respects_char_boundaries",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Fabric adapters (OpenAI/NVIDIA/Gemini/Local real; Copilot boundary-only; T040 conformance harness)",
  "LUC-NIM-1000-0365"
 ],
 "C6-R054": [
  "DISPROVEN",
  "integrated",
  "dispatch-fabric/crates/fabric-verify/src/attest.rs",
  "rejects_keyid_without_signature_bytes",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Fabric verify (DSSE/in-toto parse; signatures recorded present/absent, NOT verified)",
  "LUC-NIM-1000-0366"
 ],
 "C6-R055": [
  "DISPROVEN",
  "integrated",
  "dispatch-fabric/crates/fabric-organelles/src/registry.rs",
  "empty_name_version_or_outputs_rejected",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Fabric organelle registration (fp/fe/fv/fb over OLD organelle-core)",
  "LUC-NIM-1000-0367"
 ],
 "C6-R056": [
  "DISPROVEN",
  "integrated",
  "kernel-bench/graphapp/tests/governed_tests.rs",
  "smuggled_field_fails_admission_even_when_resealed",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Graphapp engine (deterministic tick engine, snapshot isolation, counted host injection)",
  "LUC-NIM-1000-0416"
 ],
 "C6-R057": [
  "DISPROVEN",
  "integrated",
  "kernel-bench/graphapp/tests/governed_tests.rs",
  "smuggled_field_fails_admission_even_when_resealed",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Graphapp classes (PageRank / Ledger / Counter actor classes)",
  "LUC-NIM-1000-0417"
 ],
 "C6-R058": [
  "DISPROVEN",
  "integrated",
  "kernel-bench/graphapp/tests/governed_tests.rs",
  "smuggled_field_fails_admission_even_when_resealed",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Graphapp self-correction substrate (versioned invalidation, cone-local recompute, from-scratch oracle)",
  "LUC-NIM-1000-0418"
 ],
 "C6-R059": [
  "DISPROVEN",
  "integrated",
  "kernel-bench/graphapp/tests/governed_tests.rs",
  "smuggled_field_fails_admission_even_when_resealed",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Graphapp Governor (merge governance: permission classes, grants, sealed decisions)",
  "LUC-NIM-1000-0419"
 ],
 "C6-R060": [
  "DISPROVEN",
  "integrated",
  "kernel-bench/graphapp/tests/governed_tests.rs",
  "smuggled_field_fails_admission_even_when_resealed",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Graphapp kernel export (Governor decisions transcribed into ref-guards records/claims law)",
  "LUC-NIM-1000-0420"
 ],
 "C6-R061": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/guardwire-graph/src/lib.rs",
  "assembly_fails_when_promotion_capability_names_unknown_or_revoked_principal",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Host boundary (principal registry + grant issue/verify + ceilings)",
  "LUC-NIM-1000-0350"
 ],
 "C6-R062": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/guardwire-graph/src/injection.rs",
  "crash_between_reserve_and_confirm_leaves_reserved_unknown_and_retry_never_reperforms",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Injection seam (durable effect reservation around engine injection)",
  "LUC-NIM-1000-0351"
 ],
 "C6-R063": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/guardwire-graph/src/merge.rs",
  "existing_artifact_cited_under_the_wrong_class_is_not_applied",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Merge seam (Governor behind kernel PromotionGate; claim-reconciler-STYLE evidence resolution)",
  "LUC-NIM-1000-0352"
 ],
 "C6-R064": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/guardwire-graph/src/receipts.rs",
  "tampering_with_any_of_the_five_h06_fields_fails_verification_naming_the_record",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Receipt flow (ONE PL chain for the composition; hardcoded actor constant)",
  "LUC-NIM-1000-0353"
 ],
 "C6-R065": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/guardwire-graph/src/bin/dispatcher.rs",
  "absent_graph_refused_fixture_dev_only_config_wins",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Production dispatcher (only production-path binary in the neighborhood)",
  "LUC-NIM-1000-0354"
 ],
 "C6-R066": [
  "PROVEN",
  "integrated-blocker-receipt",
  "litebox-organelle-host/src/sandbox.rs",
  "clone_denied_by_default_filter",
  "litebox_shim_linux path dep does not compile (E0433 path::Arg at litebox/litebox_shim_linux/src/syscalls/file.rs:377, outside lane owner); fix import/pin then cargo test --offline -j1 --test nim296_rows66_71",
  "outer_sandbox_setup",
  "LUC-NIM-1000-0407"
 ],
 "C6-R067": [
  "PROVEN",
  "integrated-blocker-receipt",
  "litebox-organelle-host/src/sandbox.rs",
  "clone_denied_by_default_filter",
  "litebox_shim_linux path dep does not compile (E0433 path::Arg at litebox/litebox_shim_linux/src/syscalls/file.rs:377, outside lane owner); fix import/pin then cargo test --offline -j1 --test nim296_rows66_71",
  "seccomp_deny_by_default_filter",
  "LUC-NIM-1000-0408"
 ],
 "C6-R068": [
  "PROVEN",
  "integrated-blocker-receipt",
  "litebox-organelle-host/src/manifest.rs",
  "auth_malformed_hex_and_max_expiry_error_not_panic",
  "litebox_shim_linux path dep does not compile (E0433 path::Arg at litebox/litebox_shim_linux/src/syscalls/file.rs:377, outside lane owner); fix import/pin then cargo test --offline -j1 --test nim296_rows66_71; correction: empty/invalid signature with trusted key is rejected fail-closed, UnverifiedLocal only when no --trusted-key",
  "signed_run_manifest_auth",
  "LUC-NIM-1000-0421"
 ],
 "C6-R071": [
  "PROVEN",
  "integrated-blocker-receipt",
  "litebox-organelle-host/src/organelle_impl.rs",
  "litebox_host_organelle",
  "litebox_shim_linux path dep does not compile (E0433 path::Arg, outside owner); fix import/pin then run nim296_rows66_71 cargo test",
  "litebox_host_organelle",
  "LUC-NIM-1000-0423"
 ],
 "C6-R072": [
  "DISPROVEN",
  "integrated",
  "canon/src/cjson.rs",
  "u64_beyond_i64_rejected",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "hash_chained_normative_store",
  "LUC-NIM-1000-0424"
 ],
 "C6-R073": [
  "DISPROVEN",
  "integrated",
  "canon/src/context.rs",
  "receipt_deterministic_given_inputs",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "context_receipt",
  "LUC-NIM-1000-0425"
 ],
 "C6-R075": [
  "PROVEN",
  "integrated",
  "canon/src/organelle.rs",
  "registers_and_serves_through_host_with_receipts",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "canon_organelle",
  "LUC-NIM-1000-0427"
 ],
 "C6-R076": [
  "DISPROVEN",
  "integrated",
  "eventd/src/main.rs",
  "torn_tail_recovery_preserves_evidence_before_truncating",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "event_bus_daemon",
  "LUC-NIM-1000-0368"
 ],
 "C6-R078": [
  "DISPROVEN",
  "integrated",
  "watchtower/src/main.rs",
  "host_cookie_parsing_fails_closed",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "ops_telemetry_store",
  "LUC-NIM-1000-0369"
 ],
 "C6-R079": [
  "DISPROVEN",
  "integrated",
  "watchtower/src/main.rs",
  "host_cookie_parsing_fails_closed",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "agent_registry_projection",
  "LUC-NIM-1000-0370"
 ],
 "C6-R080": [
  "DISPROVEN",
  "integrated",
  "absurd-leadtime/src/lib.rs",
  "weighted_percentile",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "leadtime_analytics",
  "LUC-NIM-1000-0428"
 ],
 "C6-R081": [
  "DISPROVEN",
  "integrated",
  "evidence-desk-v03/evidence-desk-engine/src/engine.ts",
  "layer",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "deterministic_claim_checker",
  "LUC-NIM-1000-0429"
 ],
 "C6-R082": [
  "PROVEN",
  "integrated-blocker-receipt",
  "evidence-desk-v03/evidence-desk-engine/src/wink.ts",
  "winkProfile",
  "install evidence-desk-engine deps (network npm install, node_modules absent) then vitest run; source present, runtime unexecuted",
  "text_comparison_lenses_and_calibration",
  "LUC-NIM-1000-0430"
 ],
 "C6-R083": [
  "DISPROVEN",
  "integrated",
  "manualforge/src/main.rs",
  "malformed_block_is_meta_error_not_silence",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "manual_law_engine",
  "LUC-NIM-1000-0431"
 ],
 "C6-R084": [
  "DISPROVEN",
  "integrated",
  "manualforge/src/main.rs",
  "malformed_block_is_meta_error_not_silence",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "tier1_manual_generator",
  "LUC-NIM-1000-0432"
 ],
 "C6-R085": [
  "DISPROVEN",
  "integrated",
  "manualforge/src/main.rs",
  "malformed_block_is_meta_error_not_silence",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "manual_signing_wsig1",
  "LUC-NIM-1000-0433"
 ],
 "C6-R086": [
  "DISPROVEN",
  "integrated",
  "manualforge/src/main.rs",
  "malformed_block_is_meta_error_not_silence",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "clause_extraction_cli",
  "LUC-NIM-1000-0434"
 ],
 "C6-R087": [
  "PROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-core/src/gate.rs",
  "reproducible_obligation_without_registered_checker_fails_closed",
  "Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA; DECISION-REPORT.md) + git custody landing",
  "completion_gate",
  "LUC-NIM-1000-0355"
 ],
 "C6-R088": [
  "PROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-core/src/identity.rs",
  "reregister_after_revoke_is_rejected_and_revocation_sticks",
  "Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA; DECISION-REPORT.md) + git custody landing; candidate_patch corrupt as supplied (git apply --check fails), not applied",
  "principal_key_registry",
  "LUC-NIM-1000-0356"
 ],
 "C6-R090": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "recordEnvelopeRejection",
  "authorized NIM serving probe + served-model attestation for this model (no firing in this lane); listing/consumer refs verified offline, listing != serving",
  "Nvidia NIM chat other model IDs",
  "LUC-NIM-1000-0435"
 ],
 "C6-R092": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "/opt/hatch/connectors/google_drive/CONNECTOR.md",
  "Google Drive",
  "live connector status probe outside lane authorization (no live probe in this lane); connector custody/docs verified offline",
  "Google Drive connector",
  "LUC-NIM-1000-0437"
 ],
 "C6-R180": [
  "PROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-runtime/src/gate_store.rs",
  "ra10b_unverifiable_done_is_refused_at_commit",
  "Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA; DECISION-REPORT.md) + git custody landing",
  "durable_completion_store",
  "LUC-NIM-1000-0371"
 ],
 "C6-R218": [
  "DISPROVEN",
  "integrated",
  "compute/queue.py",
  "_lease_expired",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "CAS claim + production task queue",
  "LUC-NIM-1000-0372"
 ],
 "C6-R219": [
  "DISPROVEN",
  "integrated",
  "compute/router.py",
  "_execute_with_fallback_locked",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Deterministic lexicographic compute router with replayable decision receipts",
  "LUC-NIM-1000-0373"
 ],
 "C6-R220": [
  "DISPROVEN",
  "integrated",
  "compute/governor.py",
  "_codify",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Compute governor (allocation authority over the router)",
  "LUC-NIM-1000-0374"
 ],
 "C6-R222": [
  "DISPROVEN",
  "integrated",
  "compute/budget.py",
  "suggest_quota_work",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Scarce-budget enforcer + quota burn policy",
  "LUC-NIM-1000-0375"
 ],
 "C6-R223": [
  "DISPROVEN",
  "integrated",
  "compute/integrity.py",
  "_reject_out_of_range_ints",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Hash-chained append-only log integrity + snapshot sealing + receipt binding",
  "LUC-NIM-1000-0376"
 ],
 "C6-R224": [
  "DISPROVEN",
  "integrated",
  "compute/ledger.py",
  "_check_envelope_integrity",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Universal execution ledger with identity gate + receipt-envelope emission",
  "LUC-NIM-1000-0377"
 ],
 "C6-R225": [
  "DISPROVEN",
  "integrated",
  "compute/envelope.py",
  "_reject_out_of_range_ints",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "lucidota-receipt/1 envelope (Python port of the Rust proof-ledger envelope)",
  "LUC-NIM-1000-0378"
 ],
 "C6-R226": [
  "DISPROVEN",
  "integrated",
  "compute/dispatch.py",
  "fail_dispatch",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Dispatch supervision protocol (supervised async handoff with deadlines)",
  "LUC-NIM-1000-0379"
 ],
 "C6-R228": [
  "DISPROVEN",
  "integrated",
  "compute/court.py",
  "_unknown",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Constitutional DONE gate (court): completion verdicts derived from receipt-bound evidence",
  "LUC-NIM-1000-0380"
 ],
 "C6-R230": [
  "DISPROVEN",
  "integrated",
  "compute/merge.py",
  "refuse",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Test-gated merge pipeline for compute factory branches (G1\u2013G6)",
  "LUC-NIM-1000-0381"
 ],
 "C6-R231": [
  "DISPROVEN",
  "integrated",
  "compute/errors.py",
  "dropped_count",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Consistent corrupt/missing/partial input-file policy",
  "LUC-NIM-1000-0382"
 ],
 "C6-R232": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "compute/warroom.py",
  "_render_evidence",
  "candidate Rust warroom.rs port patch is corrupt as supplied (git apply --check: corrupt patch at line 194) and no Rust pack() landed; prerequisite: repaired patch + cargo test + byte-equivalence vs compute/warroom.py pack()",
  "War-room prompt packer for scarce Ultra calls",
  "LUC-NIM-1000-0383"
 ],
 "C6-R233": [
  "DISPROVEN",
  "integrated",
  "compute/adapters/subprocess_adapter.py",
  "register_subprocess",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Provider adapters (describe/register/execute per source)",
  "LUC-NIM-1000-0384"
 ],
 "C6-R234": [
  "DISPROVEN",
  "integrated",
  "compute/nvidia_rpm.py",
  "_denied_view",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Deterministic token-bucket rate limiters (disk-persisted, cross-process)",
  "LUC-NIM-1000-0385"
 ],
 "C6-R261": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/exchange/worker.js",
  "recordEnvelopeRejection",
  "rollback-only snapshot DISPROVEN as current source; factory-takeover not git - prerequisite: git custody + current-source landing (receipt hash-pinned in compute custody probe); claim-resume truncation was excerpt-bound (worker.js 3529 lines)",
  "Exchange durable job store: D1 jobs/leases/claims/executions with atomic conditional-UPDATE claim, claim+execution atomic batch, claim resume, idempotent conditional completion, expiry/zombie/orphan-lease sweep with replan (defer cap 8)",
  "LUC-NIM-1000-0386"
 ],
 "C6-R262": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/exchange/worker.js",
  "recordEnvelopeRejection",
  "rollback-only snapshot DISPROVEN as current source; factory-takeover not git - prerequisite: git custody + current-source landing (receipt hash-pinned in compute custody probe)",
  "Exchange governor: ordered hard gates IDENTITY\u2192AUTHORITY\u2192DATA\u2192CAPABILITY\u2192EVIDENCE\u2192QUOTA\u2192COST\u2192MODEL\u2192CONFIG\u2192INTEGRITY\u2192EFFICIENCY with per-gate receipted trace, evidence ladder (DISCOVERED\u2192\u2026\u2192VERIFIED, only AVAILABLE/VERIFIED usable), $0 default spend, model-exact routing, per-key config knobs with receipted config_log",
  "LUC-NIM-1000-0387"
 ],
 "C6-R265": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/ai-router/ai-router.js",
  "handleAdminLanesDelete",
  "rollback-only snapshot DISPROVEN as current source; factory-takeover not git - prerequisite: git custody + current-source landing (receipt hash-pinned in compute custody probe); model cited path missing -2026-11-24 suffix, corrected",
  "OpenAI-compatible free-lane failover router: priority keyed/keyless lane tiers, failover on 429/5xx/timeout/lane-4xx, circuit-breaker incidents with deterministic failure signatures and repeat-offender backoff, adaptive per-request NVIDIA model pool selection, KV lane registry admin",
  "LUC-NIM-1000-0388"
 ],
 "C6-R283": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/guardwire-graph/src/bin/dispatcher.rs",
  "absent_graph_refused_fixture_dev_only_config_wins",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Execution boundary (Landlock + deny-by-default seccomp + rlimits; supervisor/confined-child dispatcher)",
  "LUC-NIM-1000-0392"
 ],
 "C6-R284": [
  "DISPROVEN",
  "integrated",
  "proof-ledger/rs/src/checkpoint.rs",
  "v2_signed_checkpoint_without_verification_key_fails",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Authenticated checkpoints (Ed25519 checkpoint v2 + independent verification from public material)",
  "LUC-NIM-1000-0389"
 ],
 "C6-R287": [
  "PROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-bin/src/main.rs",
  "write_private_atomic",
  "Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA; DECISION-REPORT.md) + git custody landing; engine_node.rs absent from recovered luci2ota-bin (babel_bridge/main/store only)",
  "luci2ota_bin_engine_invocation",
  "LUC-NIM-1000-0393"
 ],
 "C6-R289": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/guardwire-graph/src/receipts.rs",
  "tampering_with_any_of_the_five_h06_fields_fails_verification_naming_the_record",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Durable work leases + governed cancellation (workrun/cancel seam: worklease composition over ref-lease-queue, termination_verified receipts)",
  "LUC-NIM-1000-0341"
 ],
 "C6-R290": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/guardwire-graph/src/bin/dispatcher.rs",
  "absent_graph_refused_fixture_dev_only_config_wins",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Typed tool errors (ErrorKind contract + ToolError; agent/developer message split enforced by construction)",
  "LUC-NIM-1000-0390"
 ],
 "C6-R292": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/organelle-manifest/src/lib.rs",
  "row7_unsupported_keyword_refused_and_new_keywords_enforced",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Tool requirements + behavior annotation layer (ToolRequirements triple, Behavior flags, fail-closed validation, MCP _meta surfacing)",
  "LUC-NIM-1000-0391"
 ],
 "C6-R293": [
  "PROVEN",
  "integrated-blocker-receipt",
  "sun-eater/integration/ARCADE-C4-EVAL-SPEC.md",
  "ARCADE",
  "spec-only: separately-justified implementation lane for eval scoring (extend organelle-equivalence or new crate) with tests",
  "Eval scoring framework (weighted critics + rubric thresholds, capture mode, comparative tracks)",
  "LUC-NIM-1000-0394"
 ],
 "C6-R294": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/guardwire-graph/src/bin/dispatcher.rs",
  "absent_graph_refused_fixture_dev_only_config_wins",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "CATE hook contract (Access/Pre/Post hooks with per-hook failure_mode as stated policy data)",
  "LUC-NIM-1000-0345"
 ]
}

CITE_PINNED = {"C6-R024", "C6-R027", "C6-R046", "C6-R054", "C6-R067"}
PATCH_PINNED = {"C6-R037", "C6-R041", "C6-R046", "C6-R088", "C6-R232"}
def load():
    led = list(csv.DictReader(open(W / "nim-2000-2026-12-24/integration-ledger.csv")))
    by_call = {r["call_id"]: r for r in led}
    calls = {r["id"]: r for r in csv.DictReader(open(THIRD / "calls.csv"))}
    man = {j["id"]: j for j in json.load(open(THIRD / "binding-manifest.json"))["jobs"]}
    qs = {q["id"]: q for q in (json.loads(l) for l in open(THIRD / "quarantine/results.jsonl"))}
    return by_call, calls, man, qs
def resolve(f, man_paths):
    if not f: return None
    p = Path(f)
    if p.is_absolute() and p.exists(): return p
    if (W / f).exists(): return W / f
    for mp in man_paths:
        if mp.endswith("/" + f) or Path(mp).name == Path(f).name:
            return W / mp
    return None
def check(row_override=None, anchor_override=None):
    errs, checks = [], 0
    by_call, calls, man, qs = load()
    checks += 3
    if len(T) != 94: errs.append(f"table={len(T)} != 94")
    if Counter(v[1] for v in T.values()) != Counter({"integrated": 73, "integrated-blocker-receipt": 21}):
        errs.append(f"status split {Counter(v[1] for v in T.values())} != 73/21")
    if Counter(v[0] for v in T.values()) != Counter({"DISPROVEN": 70, "PROVEN": 21, "UNKNOWN": 3}):
        errs.append(f"adjudication split {Counter(v[0] for v in T.values())} != 70/21/3")
    for cid, (adj, status, af, anchor, note, name, jid) in sorted(T.items()):
        slot = by_call.get(cid); checks += 1
        if not slot: errs.append(f"{cid} not in ledger"); continue
        q = qs.get(jid); checks += 1
        if slot["source_job"] != jid: errs.append(f"{cid} ledger source_job {slot['source_job']} != {jid}")
        if not q or q["kind"] != "BUILD" or not q["usable"] or q["finish_reason"] != "stop":
            errs.append(f"{cid} {jid} not usable BUILD in quarantine"); continue
        raw = (THIRD / "staged" / f"{jid}.json").read_bytes()
        staged = json.loads(raw)
        prompt = "\n\n".join(m["content"] for m in staged["messages"])
        m = re.search(r"Registry identity.*?\n?(\{.*?\})\nRow-specific", prompt, re.S)
        reg = json.loads(m.group(1)) if m else {}
        row = row_override if (row_override and cid == sorted(T)[0]) else int(slot["row"])
        for nm, ok in [
            ("staged sha", hashlib.sha256(raw).hexdigest() == man[jid]["bound_request_sha256"]),
            ("prompt job id", f"Job ID: {jid}" in prompt),
            ("prompt row", reg.get("row") == row),
            ("prompt registry", reg.get("registry_id") == calls[jid]["full_registry_id"]),
            ("prompt owner", reg.get("owner") == slot["owner"]),
            ("prompt name", reg.get("canonical_name") == name),
            ("calls row", int(calls[jid]["registry_row"]) == int(slot["row"])),
            ("calls kind", calls[jid]["kind"] == "BUILD"),
            ("manifest row", man[jid]["registry_row"] == int(slot["row"])),
            ("manifest kind", man[jid]["kind"] == "BUILD"),
            ("ledger cycle", slot["cycle"] == "6"),
        ]:
            checks += 1
            if not ok: errs.append(f"{cid} {jid} binding: {nm}")
        man_paths = [s["path"] for s in man[jid].get("sources", [])]
        checks += 1
        if not man_paths or not all((W / p).exists() or Path(p).exists() for p in man_paths):
            errs.append(f"{cid} manifest sources missing on disk: {man_paths}")
        try:
            c = json.loads(q["content"]); checks += 2
            if c.get("job_id") != jid: errs.append(f"{cid} content job_id {c.get('job_id')}")
            if c.get("registry_id") != calls[jid]["full_registry_id"]:
                errs.append(f"{cid} content registry mismatch")
            if cid in PATCH_PINNED:
                checks += 1
                if not c.get("candidate_patch"):
                    errs.append(f"{cid} patch pin stale: candidate_patch gone, re-adjudicate")
                else:
                    with tempfile.NamedTemporaryFile("w", suffix=".patch", delete=False) as tf:
                        tf.write(c["candidate_patch"]); fn = tf.name
                    r = subprocess.run(["git", "apply", "--check", "--whitespace=nowarn", fn],
                                       cwd=W, capture_output=True, text=True)
                    os.unlink(fn)
                    if r.returncode == 0:
                        errs.append(f"{cid} patch now applies cleanly: corrupt-patch pin stale, re-adjudicate")
            elif c.get("candidate_patch"):
                errs.append(f"{cid} unexpected candidate_patch present")
            for cl in c.get("claims") or []:
                f = cl.get("cited_file"); checks += 1
                if not f: continue
                rp = resolve(f, man_paths)
                if rp is None or not rp.exists():
                    if cid not in CITE_PINNED: errs.append(f"{cid} cited file unresolved {f}")
                    continue
                a, b = cl.get("start_line"), cl.get("end_line")
                if isinstance(a, int) and isinstance(b, int):
                    n = sum(1 for _ in open(rp, errors="ignore"))
                    checks += 1
                    if not (1 <= a <= b <= n + 5) and cid not in CITE_PINNED:
                        errs.append(f"{cid} citation range {a}-{b} vs {f} lines={n}")
        except Exception as e:
            checks += 1
            errs.append(f"{cid} content unparseable: {e}")
        if anchor_override and cid == sorted(T)[0]: anchor = anchor_override
        checks += 1
        p = Path(af) if Path(af).is_absolute() else W / af
        if not p.exists() or anchor.lower() not in p.read_text(errors="ignore").lower():
            errs.append(f"{cid} anchor missing: {anchor!r} in {af}")
        checks += 1
        if status == "integrated-blocker-receipt" and not note:
            errs.append(f"{cid} blocker-receipt without exact blocker")
    return checks, errs
if __name__ == "__main__":
    if "--self-test" in sys.argv:
        _, e1 = check(row_override=999)
        _, e2 = check(anchor_override="ANCHOR_THAT_DOES_NOT_EXIST_XYZ")
        assert any("prompt row" in e for e in e1), e1
        assert any("anchor missing" in e for e in e2), e2
        print("self-test PASS: permuted row binding and bogus anchor both detected")
    checks, errs = check()
    print(f"slots=94 (C6 BUILD) statuses={dict(Counter(v[1] for v in T.values()))} "
          f"adjudication={dict(Counter(v[0] for v in T.values()))}")
    print(f"checks={checks} errors={len(errs)}")
    for e in errs: print("ERR", e)
    sys.exit(1 if errs else 0)
