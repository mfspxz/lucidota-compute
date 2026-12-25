#!/usr/bin/env python3
"""C4 BREAK new 69 usable integration probe (snapshot rechecked at dispatch).
No NIM fired; reads quarantine + staged prompts + ledger + live source only.
Rechecked: BREAK usable distinct 118 = 49 already integrated (36 integrated +
13 blocker-receipt, prior batch) + 69 queued-existing (this frozen scope;
BREAK firing continued after snapshot, later arrivals out of scope).
Binding per slot by job id: ledger source_job/row/owner, calls.csv
registry_row/full_registry_id/kind, binding-manifest registry_row +
bound_request_sha256 (recomputed over staged bytes), staged prompt Job ID +
Registry identity (row/registry_id/owner/canonical_name), content
job_id/registry_id -- 0 mismatches at generation. Contents: 50 PROPOSAL +
17 CUSTODY_BLOCKED + 2 UNPARSEABLE (C4-R033/R262, pinned UNKNOWN
blocker-receipt). 4 candidate_patches pinned, none applied: C4-R032/R037
apply cleanly but rejected (gated-row unexecuted tests / bound-source
mismatch), C4-R071/R073 corrupt as supplied (R073 also FAKE_HASH semantics).
Claim citations resolve with in-range spans, 0 pinned exceptions.
Adjudication vs full local source: mechanism/negative-control anchor per slot
in bound owner source (same-row C6/C5 anchor precedent, C4-R034 manual
verify_match_and_mismatch; presence not acceptance proof, residual UNKNOWN
recorded). Excerpt-bound CUSTODY_BLOCKED refuted by full source = DISPROVEN;
PROPOSAL with verified anchor = PROVEN; inherited exact blocker from same-row
blocker-receipt (operator ontology / kernel_signature wiring / litebox compile /
Louisiana merge-target / stage164 rollback-non-git / eval implementation;
slot-specific malformed-content blockers C5-R026/C5-R232/C6-R232 NOT inherited)
= integrated-blocker-receipt with that exact blocker.
Usage: probe_c4_break_new69.py [--self-test]
"""
import csv, hashlib, json, re, subprocess, sys, tempfile, os
from collections import Counter
from pathlib import Path
W = Path.home() / "workspace"
THIRD = W / "nim-third-1000-2026-12-24"
# call_id -> [adjudication, status, anchor_file, anchor, blocker_or_residual, name, job, phase]
T = {
 "C4-R006": [
  "PROVEN",
  "integrated",
  "organelles/crates/claim-reconciler/src/lib.rs",
  "self_attestation_refused_per_caller_then_granted_with_attest_grant",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Claim Reconciler (append-only defeat/supersession book)",
  "LUC-NIM-1000-0691",
  "BREAK"
 ],
 "C4-R015": [
  "PROVEN",
  "integrated",
  "organelles/crates/ref-payout-split/src/lib.rs",
  "jsonl_round_trip_and_tamper_refusal",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Payout split (exact integer split + append-only verified ledger; real payouts refused by construction)",
  "LUC-NIM-1000-0705",
  "BREAK"
 ],
 "C4-R016": [
  "PROVEN",
  "integrated",
  "organelles/crates/ref-device-discovery/src/lib.rs",
  "sign_and_verify_roundtrip_and_tamper_detection",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Device discovery + signed compute advertisement",
  "LUC-NIM-1000-0706",
  "BREAK"
 ],
 "C4-R017": [
  "PROVEN",
  "integrated",
  "organelles/crates/ref-gtfs-rt-decode/src/lib.rs",
  "decode_rejects_bad_hex",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "GTFS-RT decode (byte-parity Rust port of production JS)",
  "LUC-NIM-1000-0707",
  "BREAK"
 ],
 "C4-R020": [
  "PROVEN",
  "integrated",
  "organelles/crates/ref-breaker-quota/src/lib.rs",
  "half_open_probe_failure_reopens_with_escalated_cooldown",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Breaker + quota (no presets; atomic check-and-consume; replay-deterministic trace)",
  "LUC-NIM-1000-0692",
  "BREAK"
 ],
 "C4-R022": [
  "PROVEN",
  "integrated",
  "organelles/crates/ref-cf-storage/src/lib.rs",
  "transport_failure_is_transport_variant",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Cloudflare storage face (KV/D1/R2/Queue over REST v4 + wasm bindings; credentials injected, never read)",
  "LUC-NIM-1000-0693",
  "BREAK"
 ],
 "C4-R023": [
  "PROVEN",
  "integrated",
  "organelles/crates/ref-edge-worker-shell/src/lib.rs",
  "unauthenticated_request_is_rejected_before_any_handler_runs",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Edge worker shell (gate-before-routing, fail-closed secret gate, timing-safe compare)",
  "LUC-NIM-1000-0694",
  "BREAK"
 ],
 "C4-R024": [
  "PROVEN",
  "integrated",
  "organelles/crates/ref-https-transport/src/lib.rs",
  "header_crlf_and_truncation_are_unignorable",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "HTTPS transport (one trait, native ureq+rustls / wasm fetch; any HTTP status is data)",
  "LUC-NIM-1000-0695",
  "BREAK"
 ],
 "C4-R025": [
  "PROVEN",
  "integrated",
  "organelles/crates/ref-graph-store/src/lib.rs",
  "unknown_stays_unknown_in_every_query_shape",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Graph store (ternary assertions, temporal validity, byte-identical memory/SQLite backends)",
  "LUC-NIM-1000-0708",
  "BREAK"
 ],
 "C4-R026": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/ref-code-graph-parse/src/lib.rs",
  "config_has_no_default_and_rejects_empty",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; same-row slot-specific malformed-content blocker NOT inherited",
  "Code graph parse (syn-only Rust parser emitting graph-store assertions)",
  "LUC-NIM-1000-0709",
  "BREAK"
 ],
 "C4-R027": [
  "PROVEN",
  "integrated",
  "organelles/crates/ref-template-engine/src/engine.rs",
  "find_top_level_in",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Template engine (Jinja2 subset, byte-identical harvest from Regulator Router)",
  "LUC-NIM-1000-0710",
  "BREAK"
 ],
 "C4-R028": [
  "PROVEN",
  "integrated",
  "organelles/crates/ref-mem0-client/src/lib.rs",
  "add_and_delete_without_capability_denied_and_nothing_sent",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Mem0 client (version is caller data; add returns PENDING events, not memories)",
  "LUC-NIM-1000-0711",
  "BREAK"
 ],
 "C4-R029": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "organelles/crates/ref-contracts-vm/src/contracts_vm.rs",
  "initial_state",
  "kernel_signature_valid is caller-asserted; production wiring must earn it via ref-verified-context verified_context (row30) before multisig reliance",
  "Contracts VM (Bitcoin-Script-lineage predicate VM, ~35 opcodes, no loops, fixed gas)",
  "LUC-NIM-1000-0696",
  "BREAK"
 ],
 "C4-R031": [
  "PROVEN",
  "integrated",
  "organelles/crates/ref-evidence-gate/src/forged/evidence_gate.rs",
  "gate_blocks_unknown_status_and_unrecognized_schema",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Evidence gate (claim/status classification, case-sensitive by design; no signing in crate)",
  "LUC-NIM-1000-0697",
  "BREAK"
 ],
 "C4-R032": [
  "PROVEN",
  "integrated-blocker-receipt",
  "organelles/crates/ref-epistemic-gate/tests/gate_receipt_signing.rs",
  "foreign_gate_receipt_is_rejected",
  "operator gate: Zack ontology decision (GO-50/D-25/CO-25 semantics) not decided by lane; candidate_patch applies cleanly but pinned unapplied (unexecuted proposal tests on operator-gated row)",
  "Epistemic gate / Oracle (signed receipts; promotion counts only own-key receipts)",
  "LUC-NIM-1000-0698",
  "BREAK"
 ],
 "C4-R033": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "organelles/crates/ref-ontology-terms/src/ontology.rs",
  "unknown_none",
  "quarantine content unparseable JSON (Expecting value: line 13 column 20 (char 763)); needs refire/repair, no firing in this lane; operator gate: Zack ontology decision; term content unchanged by lane",
  "Ontology terms (GO-50 canonical valence + 50-term bootstrap; O-25/C-25 UNIMPLEMENTED)",
  "LUC-NIM-1000-0699",
  "BREAK"
 ],
 "C4-R034": [
  "PROVEN",
  "integrated",
  "organelles/crates/ref-typed-hash/src/lib.rs",
  "verify_match_and_mismatch",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Typed hash (GO-50 F3; input_bytes is a size field)",
  "LUC-NIM-1000-0700",
  "BREAK"
 ],
 "C4-R035": [
  "PROVEN",
  "integrated",
  "organelles/crates/ref-typed-commit/src/lib.rs",
  "commit_without_capability_denied",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Typed commit (content-addressed commit ids; in-memory only)",
  "LUC-NIM-1000-0701",
  "BREAK"
 ],
 "C4-R037": [
  "PROVEN",
  "integrated",
  "organelles/crates/ref-text-transform/src/lib.rs",
  "bad_mode_rejected_by_schema",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; candidate_patch applies cleanly but pinned unapplied (touches ref-time-oracle, bound excerpt is ref-truth-store; model flags different component)",
  "Small ref organelles (uniform: organelle()->Arc<dyn Organelle>, 2-char codon, ops via handle, in-file tests over real Host)",
  "LUC-NIM-1000-0702",
  "BREAK"
 ],
 "C4-R045": [
  "PROVEN",
  "integrated",
  "proof-ledger/rs/src/bundle.rs",
  "bundle_lied_record_count_rejected",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "PL claim fold + audit gates + proof bundles (unsigned)",
  "LUC-NIM-1000-0656",
  "BREAK"
 ],
 "C4-R047": [
  "PROVEN",
  "integrated",
  "proof-ledger/rs/src/wsign.rs",
  "guard_repairs_missing_trailing_newline",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "PL wsign (wsig1 Ed25519 manifest signing)",
  "LUC-NIM-1000-0658",
  "BREAK"
 ],
 "C4-R048": [
  "PROVEN",
  "integrated",
  "proof-ledger/rs/src/organelle.rs",
  "registers_and_runs_full_lifecycle_with_receipts",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "PL organelle (codon pl, 14 ops, valence Candidate)",
  "LUC-NIM-1000-0659",
  "BREAK"
 ],
 "C4-R052": [
  "PROVEN",
  "integrated",
  "dispatch-fabric/crates/fabric-driver/src/driver.rs",
  "cross_workspace_plant_after_gate_revokes_acceptance",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Fabric driver loop (waves, workspaces, verifier gating; claimed verdict deliberately ignored in verifier mode)",
  "LUC-NIM-1000-0660",
  "BREAK"
 ],
 "C4-R053": [
  "PROVEN",
  "integrated",
  "dispatch-fabric/crates/fabric-adapters/src/errors.rs",
  "truncation_respects_char_boundaries",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Fabric adapters (OpenAI/NVIDIA/Gemini/Local real; Copilot boundary-only; T040 conformance harness)",
  "LUC-NIM-1000-0661",
  "BREAK"
 ],
 "C4-R054": [
  "PROVEN",
  "integrated",
  "dispatch-fabric/crates/fabric-verify/src/attest.rs",
  "rejects_keyid_without_signature_bytes",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Fabric verify (DSSE/in-toto parse; signatures recorded present/absent, NOT verified)",
  "LUC-NIM-1000-0662",
  "BREAK"
 ],
 "C4-R055": [
  "PROVEN",
  "integrated",
  "dispatch-fabric/crates/fabric-organelles/src/registry.rs",
  "empty_name_version_or_outputs_rejected",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Fabric organelle registration (fp/fe/fv/fb over OLD organelle-core)",
  "LUC-NIM-1000-0663",
  "BREAK"
 ],
 "C4-R056": [
  "DISPROVEN",
  "integrated",
  "kernel-bench/graphapp/tests/governed_tests.rs",
  "smuggled_field_fails_admission_even_when_resealed",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Graphapp engine (deterministic tick engine, snapshot isolation, counted host injection)",
  "LUC-NIM-1000-0712",
  "BREAK"
 ],
 "C4-R057": [
  "DISPROVEN",
  "integrated",
  "kernel-bench/graphapp/tests/governed_tests.rs",
  "smuggled_field_fails_admission_even_when_resealed",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Graphapp classes (PageRank / Ledger / Counter actor classes)",
  "LUC-NIM-1000-0713",
  "BREAK"
 ],
 "C4-R058": [
  "DISPROVEN",
  "integrated",
  "kernel-bench/graphapp/tests/governed_tests.rs",
  "smuggled_field_fails_admission_even_when_resealed",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Graphapp self-correction substrate (versioned invalidation, cone-local recompute, from-scratch oracle)",
  "LUC-NIM-1000-0714",
  "BREAK"
 ],
 "C4-R059": [
  "DISPROVEN",
  "integrated",
  "kernel-bench/graphapp/tests/governed_tests.rs",
  "smuggled_field_fails_admission_even_when_resealed",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Graphapp Governor (merge governance: permission classes, grants, sealed decisions)",
  "LUC-NIM-1000-0715",
  "BREAK"
 ],
 "C4-R060": [
  "DISPROVEN",
  "integrated",
  "kernel-bench/graphapp/tests/governed_tests.rs",
  "smuggled_field_fails_admission_even_when_resealed",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Graphapp kernel export (Governor decisions transcribed into ref-guards records/claims law)",
  "LUC-NIM-1000-0716",
  "BREAK"
 ],
 "C4-R066": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "litebox-organelle-host/src/sandbox.rs",
  "clone_denied_by_default_filter",
  "litebox_shim_linux path dep does not compile (E0433 path::Arg at litebox/litebox_shim_linux/src/syscalls/file.rs:377, outside lane owner); fix import/pin then cargo test --offline -j1 --test nim296_rows66_71",
  "outer_sandbox_setup",
  "LUC-NIM-1000-0703",
  "BREAK"
 ],
 "C4-R067": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "litebox-organelle-host/src/sandbox.rs",
  "clone_denied_by_default_filter",
  "litebox_shim_linux path dep does not compile (E0433 path::Arg at litebox/litebox_shim_linux/src/syscalls/file.rs:377, outside lane owner); fix import/pin then cargo test --offline -j1 --test nim296_rows66_71",
  "seccomp_deny_by_default_filter",
  "LUC-NIM-1000-0704",
  "BREAK"
 ],
 "C4-R068": [
  "PROVEN",
  "integrated-blocker-receipt",
  "litebox-organelle-host/src/manifest.rs",
  "auth_malformed_hex_and_max_expiry_error_not_panic",
  "litebox_shim_linux path dep does not compile (E0433 path::Arg at litebox/litebox_shim_linux/src/syscalls/file.rs:377, outside lane owner); fix import/pin then cargo test --offline -j1 --test nim296_rows66_71",
  "signed_run_manifest_auth",
  "LUC-NIM-1000-0717",
  "BREAK"
 ],
 "C4-R071": [
  "PROVEN",
  "integrated-blocker-receipt",
  "litebox-organelle-host/src/organelle_impl.rs",
  "litebox_host_organelle",
  "litebox_shim_linux path dep does not compile (E0433 path::Arg at litebox/litebox_shim_linux/src/syscalls/file.rs:377, outside lane owner); fix import/pin then cargo test --offline -j1 --test nim296_rows66_71; candidate_patch corrupt as supplied (git apply --check: patch with only garbage at line 5), pinned unapplied",
  "litebox_host_organelle",
  "LUC-NIM-1000-0719",
  "BREAK"
 ],
 "C4-R072": [
  "PROVEN",
  "integrated",
  "canon/src/cjson.rs",
  "u64_beyond_i64_rejected",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "hash_chained_normative_store",
  "LUC-NIM-1000-0720",
  "BREAK"
 ],
 "C4-R073": [
  "PROVEN",
  "integrated",
  "canon/src/context.rs",
  "receipt_deterministic_given_inputs",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; candidate_patch corrupt as supplied (git apply --check: corrupt patch at line 8) and semantically rejected (FAKE_HASH replaces store::GENESIS), pinned unapplied",
  "context_receipt",
  "LUC-NIM-1000-0721",
  "BREAK"
 ],
 "C4-R074": [
  "DISPROVEN",
  "integrated",
  "canon/src/deploy.rs",
  "wrong_embedded_key_is_unknown",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "signed_deployment_identity_manifest",
  "LUC-NIM-1000-0722",
  "BREAK"
 ],
 "C4-R075": [
  "PROVEN",
  "integrated",
  "canon/src/organelle.rs",
  "registers_and_serves_through_host_with_receipts",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "canon_organelle",
  "LUC-NIM-1000-0723",
  "BREAK"
 ],
 "C4-R076": [
  "DISPROVEN",
  "integrated",
  "eventd/src/main.rs",
  "torn_tail_recovery_preserves_evidence_before_truncating",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "event_bus_daemon",
  "LUC-NIM-1000-0664",
  "BREAK"
 ],
 "C4-R078": [
  "DISPROVEN",
  "integrated",
  "watchtower/src/main.rs",
  "host_cookie_parsing_fails_closed",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "ops_telemetry_store",
  "LUC-NIM-1000-0665",
  "BREAK"
 ],
 "C4-R079": [
  "DISPROVEN",
  "integrated",
  "watchtower/src/main.rs",
  "host_cookie_parsing_fails_closed",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "agent_registry_projection",
  "LUC-NIM-1000-0666",
  "BREAK"
 ],
 "C4-R080": [
  "PROVEN",
  "integrated",
  "absurd-leadtime/src/lib.rs",
  "weighted_percentile",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "leadtime_analytics",
  "LUC-NIM-1000-0724",
  "BREAK"
 ],
 "C4-R081": [
  "PROVEN",
  "integrated",
  "evidence-desk-v03/evidence-desk-engine/src/engine.ts",
  "layer",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "deterministic_claim_checker",
  "LUC-NIM-1000-0725",
  "BREAK"
 ],
 "C4-R083": [
  "DISPROVEN",
  "integrated",
  "manualforge/src/main.rs",
  "malformed_block_is_meta_error_not_silence",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "manual_law_engine",
  "LUC-NIM-1000-0727",
  "BREAK"
 ],
 "C4-R180": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-runtime/src/gate_store.rs",
  "ra10b_unverifiable_done_is_refused_at_commit",
  "Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA; DECISION-REPORT.md) + git custody landing",
  "durable_completion_store",
  "LUC-NIM-1000-0667",
  "BREAK"
 ],
 "C4-R218": [
  "PROVEN",
  "integrated",
  "compute/queue.py",
  "_lease_expired",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "CAS claim + production task queue",
  "LUC-NIM-1000-0668",
  "BREAK"
 ],
 "C4-R219": [
  "PROVEN",
  "integrated",
  "compute/router.py",
  "_execute_with_fallback_locked",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Deterministic lexicographic compute router with replayable decision receipts",
  "LUC-NIM-1000-0669",
  "BREAK"
 ],
 "C4-R220": [
  "PROVEN",
  "integrated",
  "compute/governor.py",
  "_codify",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Compute governor (allocation authority over the router)",
  "LUC-NIM-1000-0670",
  "BREAK"
 ],
 "C4-R222": [
  "PROVEN",
  "integrated",
  "compute/budget.py",
  "suggest_quota_work",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Scarce-budget enforcer + quota burn policy",
  "LUC-NIM-1000-0671",
  "BREAK"
 ],
 "C4-R223": [
  "PROVEN",
  "integrated",
  "compute/integrity.py",
  "_reject_out_of_range_ints",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Hash-chained append-only log integrity + snapshot sealing + receipt binding",
  "LUC-NIM-1000-0672",
  "BREAK"
 ],
 "C4-R224": [
  "PROVEN",
  "integrated",
  "compute/ledger.py",
  "_check_envelope_integrity",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Universal execution ledger with identity gate + receipt-envelope emission",
  "LUC-NIM-1000-0673",
  "BREAK"
 ],
 "C4-R225": [
  "PROVEN",
  "integrated",
  "compute/envelope.py",
  "_reject_out_of_range_ints",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "lucidota-receipt/1 envelope (Python port of the Rust proof-ledger envelope)",
  "LUC-NIM-1000-0674",
  "BREAK"
 ],
 "C4-R226": [
  "PROVEN",
  "integrated",
  "compute/dispatch.py",
  "fail_dispatch",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Dispatch supervision protocol (supervised async handoff with deadlines)",
  "LUC-NIM-1000-0675",
  "BREAK"
 ],
 "C4-R228": [
  "PROVEN",
  "integrated",
  "compute/court.py",
  "_unknown",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Constitutional DONE gate (court): completion verdicts derived from receipt-bound evidence",
  "LUC-NIM-1000-0676",
  "BREAK"
 ],
 "C4-R230": [
  "PROVEN",
  "integrated",
  "compute/merge.py",
  "refuse",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Test-gated merge pipeline for compute factory branches (G1\u2013G6)",
  "LUC-NIM-1000-0677",
  "BREAK"
 ],
 "C4-R231": [
  "PROVEN",
  "integrated",
  "compute/errors.py",
  "dropped_count",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Consistent corrupt/missing/partial input-file policy",
  "LUC-NIM-1000-0678",
  "BREAK"
 ],
 "C4-R232": [
  "PROVEN",
  "integrated",
  "compute/warroom.py",
  "_render_evidence",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; same-row slot-specific malformed-content blocker NOT inherited",
  "War-room prompt packer for scarce Ultra calls",
  "LUC-NIM-1000-0679",
  "BREAK"
 ],
 "C4-R233": [
  "PROVEN",
  "integrated",
  "compute/adapters/subprocess_adapter.py",
  "register_subprocess",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Provider adapters (describe/register/execute per source)",
  "LUC-NIM-1000-0680",
  "BREAK"
 ],
 "C4-R234": [
  "PROVEN",
  "integrated",
  "compute/nvidia_rpm.py",
  "_denied_view",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Deterministic token-bucket rate limiters (disk-persisted, cross-process)",
  "LUC-NIM-1000-0681",
  "BREAK"
 ],
 "C4-R261": [
  "PROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/exchange/worker.js",
  "recordEnvelopeRejection",
  "rollback-only snapshot DISPROVEN as current source; factory-takeover not git - prerequisite: git custody + current-source landing (receipt hash-pinned in compute custody probe)",
  "Exchange durable job store: D1 jobs/leases/claims/executions with atomic conditional-UPDATE claim, claim+execution atomic batch, claim resume, idempotent conditional completion, expiry/zombie/orphan-lease sweep with replan (defer cap 8)",
  "LUC-NIM-1000-0682",
  "BREAK"
 ],
 "C4-R262": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/exchange/worker.js",
  "recordEnvelopeRejection",
  "quarantine content unparseable JSON (Expecting value: line 81 column 22 (char 5340)); needs refire/repair, no firing in this lane; rollback-only snapshot DISPROVEN as current source; factory-takeover not git - prerequisite: git custody + current-source landing (receipt hash-pinned in compute custody probe)",
  "Exchange governor: ordered hard gates IDENTITY\u2192AUTHORITY\u2192DATA\u2192CAPABILITY\u2192EVIDENCE\u2192QUOTA\u2192COST\u2192MODEL\u2192CONFIG\u2192INTEGRITY\u2192EFFICIENCY with per-gate receipted trace, evidence ladder (DISCOVERED\u2192\u2026\u2192VERIFIED, only AVAILABLE/VERIFIED usable), $0 default spend, model-exact routing, per-key config knobs with receipted config_log",
  "LUC-NIM-1000-0683",
  "BREAK"
 ],
 "C4-R265": [
  "PROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/ai-router/ai-router.js",
  "handleAdminLanesDelete",
  "rollback-only snapshot DISPROVEN as current source; factory-takeover not git - prerequisite: git custody + current-source landing (receipt hash-pinned in compute custody probe)",
  "OpenAI-compatible free-lane failover router: priority keyed/keyless lane tiers, failover on 429/5xx/timeout/lane-4xx, circuit-breaker incidents with deterministic failure signatures and repeat-offender backoff, adaptive per-request NVIDIA model pool selection, KV lane registry admin",
  "LUC-NIM-1000-0684",
  "BREAK"
 ],
 "C4-R283": [
  "PROVEN",
  "integrated",
  "organelles/crates/guardwire-graph/src/bin/dispatcher.rs",
  "absent_graph_refused_fixture_dev_only_config_wins",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Execution boundary (Landlock + deny-by-default seccomp + rlimits; supervisor/confined-child dispatcher)",
  "LUC-NIM-1000-0688",
  "BREAK"
 ],
 "C4-R284": [
  "PROVEN",
  "integrated",
  "proof-ledger/rs/src/checkpoint.rs",
  "v2_signed_checkpoint_without_verification_key_fails",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Authenticated checkpoints (Ed25519 checkpoint v2 + independent verification from public material)",
  "LUC-NIM-1000-0685",
  "BREAK"
 ],
 "C4-R287": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-bin/src/main.rs",
  "write_private_atomic",
  "Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA; DECISION-REPORT.md) + git custody landing",
  "luci2ota_bin_engine_invocation",
  "LUC-NIM-1000-0689",
  "BREAK"
 ],
 "C4-R290": [
  "PROVEN",
  "integrated",
  "organelles/crates/guardwire-graph/src/bin/dispatcher.rs",
  "absent_graph_refused_fixture_dev_only_config_wins",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Typed tool errors (ErrorKind contract + ToolError; agent/developer message split enforced by construction)",
  "LUC-NIM-1000-0686",
  "BREAK"
 ],
 "C4-R292": [
  "PROVEN",
  "integrated",
  "organelles/crates/organelle-manifest/src/lib.rs",
  "row7_unsupported_keyword_refused_and_new_keywords_enforced",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Tool requirements + behavior annotation layer (ToolRequirements triple, Behavior flags, fail-closed validation, MCP _meta surfacing)",
  "LUC-NIM-1000-0687",
  "BREAK"
 ],
 "C4-R293": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "sun-eater/integration/ARCADE-C4-EVAL-SPEC.md",
  "ARCADE",
  "separately-justified implementation lane for eval scoring (extend organelle-equivalence or new crate) with tests",
  "Eval scoring framework (weighted critics + rubric thresholds, capture mode, comparative tracks)",
  "LUC-NIM-1000-0690",
  "BREAK"
 ]
}
PATCH_APPLIES_REJECTED = {"C4-R032", "C4-R037"}
PATCH_CORRUPT = {"C4-R071", "C4-R073"}
UNPARSEABLE = {"C4-R033", "C4-R262"}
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
            return Path(mp) if Path(mp).is_absolute() else W / mp
    return None
def check(row_override=None, anchor_override=None):
    errs, checks = [], 0
    by_call, calls, man, qs = load()
    checks += 3
    if len(T) != 69: errs.append(f"table={len(T)} != 69")
    if Counter(v[7] for v in T.values()) != Counter({"BREAK": 69}):
        errs.append("phase split != BREAK69")
    if Counter(v[1] for v in T.values()) != Counter({"integrated": 56, "integrated-blocker-receipt": 13}):
        errs.append(f"status split {Counter(v[1] for v in T.values())} != 56/13")
    if Counter(v[0] for v in T.values()) != Counter({"PROVEN": 50, "DISPROVEN": 17, "UNKNOWN": 2}):
        errs.append(f"adjudication split {Counter(v[0] for v in T.values())} != 50/17/2")
    for cid, (adj, status, af, anchor, note, name, jid, phase) in sorted(T.items()):
        slot = by_call.get(cid); checks += 1
        if not slot: errs.append(f"{cid} not in ledger"); continue
        q = qs.get(jid); checks += 1
        if slot["source_job"] != jid: errs.append(f"{cid} ledger source_job {slot['source_job']} != {jid}")
        if not q or q["kind"] != phase or not q["usable"] or q["finish_reason"] != "stop":
            errs.append(f"{cid} {jid} not usable {phase} in quarantine"); continue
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
            ("calls kind", calls[jid]["kind"] == phase),
            ("manifest row", int(man[jid]["registry_row"]) == int(slot["row"])),
            ("manifest kind", man[jid]["kind"] == phase),
            ("ledger cycle", slot["cycle"] == "4"),
        ]:
            checks += 1
            if not ok: errs.append(f"{cid} {jid} binding: {nm}")
        man_paths = [s["path"] for s in man[jid].get("sources", [])]
        checks += 1
        if not man_paths or not all((W / p).exists() or Path(p).exists() for p in man_paths):
            errs.append(f"{cid} manifest sources missing on disk: {man_paths}")
        try:
            c = json.loads(q["content"]); checks += 2
            if cid in UNPARSEABLE:
                errs.append(f"{cid} unparseable pin stale: content now parses, re-adjudicate")
            if c.get("job_id") != jid: errs.append(f"{cid} content job_id {c.get('job_id')}")
            if c.get("registry_id") != calls[jid]["full_registry_id"]:
                errs.append(f"{cid} content registry mismatch")
            if cid in PATCH_APPLIES_REJECTED or cid in PATCH_CORRUPT:
                checks += 1
                if not c.get("candidate_patch"):
                    errs.append(f"{cid} patch pin stale: candidate_patch gone, re-adjudicate")
                else:
                    with tempfile.NamedTemporaryFile("w", suffix=".patch", delete=False) as tf:
                        tf.write(c["candidate_patch"]); fn = tf.name
                    r = subprocess.run(["git", "apply", "--check", "--whitespace=nowarn", fn],
                                       cwd=W, capture_output=True, text=True)
                    os.unlink(fn)
                    if cid in PATCH_APPLIES_REJECTED and r.returncode != 0:
                        errs.append(f"{cid} patch no longer applies: rejected-patch pin stale, re-adjudicate")
                    if cid in PATCH_CORRUPT and r.returncode == 0:
                        errs.append(f"{cid} corrupt patch now applies: pin stale, re-adjudicate")
            elif c.get("candidate_patch"):
                errs.append(f"{cid} unexpected candidate_patch present")
            for cl in c.get("claims") or []:
                f = cl.get("cited_file"); checks += 1
                if not f: continue
                rp = resolve(f, man_paths)
                if rp is None or not rp.exists():
                    errs.append(f"{cid} cited file unresolved {f}"); continue
                a, b = cl.get("start_line"), cl.get("end_line")
                if isinstance(a, int) and isinstance(b, int):
                    n = sum(1 for _ in open(rp, errors="ignore")); checks += 1
                    if not (1 <= a <= b <= n + 5):
                        errs.append(f"{cid} citation range {a}-{b} vs {f} lines={n}")
        except Exception as e:
            checks += 1
            if cid not in UNPARSEABLE:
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
    print(f"slots=69 (C4 BREAK new usable) statuses={dict(Counter(v[1] for v in T.values()))} "
          f"adjudication={dict(Counter(v[0] for v in T.values()))}")
    print(f"checks={checks} errors={len(errs)}")
    for e in errs: print("ERR", e)
    sys.exit(1 if errs else 0)
