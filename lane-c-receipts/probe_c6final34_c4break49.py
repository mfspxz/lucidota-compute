#!/usr/bin/env python3
"""C6 BUILD final 34 + C4 BREAK 49 usable integration probe (snapshot rechecked).
No NIM fired; reads quarantine + staged prompts + ledger + live source only.
Rechecked: BUILD attempts 287 = 279 usable (245 already integrated + 34 final
queued-existing, this scope) + 8 error; BREAK attempts 49 = 49 usable, all
queued-existing (this scope; BREAK firing later resumed by firing lane, out of
scope). Binding per slot by job id: ledger source_job/row/owner, calls.csv
registry_row/full_registry_id/kind, binding-manifest registry_row +
bound_request_sha256 (recomputed over staged bytes), staged prompt Job ID +
Registry identity (row/registry_id/owner/canonical_name), content
job_id/registry_id -- 0 mismatches at generation. Contents: 43 PROPOSAL +
38 CUSTODY_BLOCKED + 2 UNPARSEABLE (C4-R046/R064, pinned UNKNOWN
blocker-receipt). 2 candidate_patches apply cleanly but REJECTED on inspection
(C4-R030 removes pub export verify_signed_verdict_bound_pinned; C6-R273 adds
unused use hex;), pinned, none applied. Claim citations resolve with in-range
spans except 3 pinned metadata citations (C6-R247/R276/R280). Adjudication vs
full local source: mechanism/negative-control anchor per slot in bound owner
source (same-row C6/C5 anchor precedent, presence not acceptance proof;
residual UNKNOWN recorded). Excerpt-bound CUSTODY_BLOCKED refuted by full
source = DISPROVEN; PROPOSAL with verified anchor = PROVEN; inherited exact
blocker from same-row blocker-receipt (operator/custody/live/non-git/compile/
production-impl prerequisite; slot-specific malformed-content blockers NOT
inherited) = integrated-blocker-receipt with that exact blocker.
Usage: probe_c6final34_c4break49.py [--self-test]
"""
import csv, hashlib, json, re, subprocess, sys, tempfile, os
from collections import Counter
from pathlib import Path
W = Path.home() / "workspace"
THIRD = W / "nim-third-1000-2026-12-24"
# call_id -> [adjudication, status, anchor_file, anchor, blocker_or_residual, name, job, phase]
T = {
 "C6-R213": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "full-throttle/attack-battery-2/scripts/fractal_analysis.py",
  "load_counts",
  "git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN)",
  "attack-battery-2: synthetic-history attack corpus generation + doctrine/paste feature classifiers (centroid, Vuong test)",
  "LUC-NIM-1000-0557",
  "BUILD"
 ],
 "C6-R247": [
  "DISPROVEN",
  "integrated",
  "compute/pipeline/code_snapshot.py",
  "_snapshot_import_time_digests",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Import-time code-identity snapshot + live-module drift audit",
  "LUC-NIM-1000-0574",
  "BUILD"
 ],
 "C6-R248": [
  "DISPROVEN",
  "integrated",
  "compute/pipeline/prompts.py",
  "verify_disk_index",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Prompt registry: content-addressed distribution, never authoring (PIPE-001)",
  "LUC-NIM-1000-0575",
  "BUILD"
 ],
 "C6-R249": [
  "DISPROVEN",
  "integrated",
  "compute/pipeline/artifact_cache.py",
  "invalidate",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Content-addressed artifact cache for deterministic units",
  "LUC-NIM-1000-0576",
  "BUILD"
 ],
 "C6-R250": [
  "DISPROVEN",
  "integrated",
  "compute/pipeline/receipt_export.py",
  "export_intoto_statement",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Sealed run-receipt export to in-toto/SLSA interop format",
  "LUC-NIM-1000-0577",
  "BUILD"
 ],
 "C6-R251": [
  "DISPROVEN",
  "integrated",
  "compute/pipeline/wave_reconcile.py",
  "load_falsification_entries",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Wave accounting reconciliation CLI",
  "LUC-NIM-1000-0578",
  "BUILD"
 ],
 "C6-R252": [
  "DISPROVEN",
  "integrated",
  "compute/pipeline/live_adapters.py",
  "DeepSeekDirectAdapter",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Live provider adapters for pipeline --live mode",
  "LUC-NIM-1000-0579",
  "BUILD"
 ],
 "C6-R253": [
  "DISPROVEN",
  "integrated",
  "compute/twotier/src/lib.rs",
  "escalated_brief_without_failure_note_still_well_formed",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Two-tier model routing + failure-triggered escalation policy (Rust)",
  "LUC-NIM-1000-0580",
  "BUILD"
 ],
 "C6-R254": [
  "DISPROVEN",
  "integrated",
  "compute/etl-scaffold/krx-etl/src/pipeline.rs",
  "pipeline",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Typed ETL pipeline scaffold with sealed stage receipts + hash-chained lineage (Rust)",
  "LUC-NIM-1000-0581",
  "BUILD"
 ],
 "C6-R255": [
  "DISPROVEN",
  "integrated",
  "compute/organelles/adapter.py",
  "handle_statusfile",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Organelle-host surface adapter for compute capabilities (unix-socket JSON-lines)",
  "LUC-NIM-1000-0582",
  "BUILD"
 ],
 "C6-R256": [
  "DISPROVEN",
  "integrated",
  "compute/operator-artifacts/track-k/gate_runner.py",
  "classify",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Deterministic release-gate evidence collectors + gate evaluator (track-k)",
  "LUC-NIM-1000-0583",
  "BUILD"
 ],
 "C6-R257": [
  "DISPROVEN",
  "integrated",
  "compute/operator-artifacts/track-g/media-tagger/tagger.py",
  "build_parser",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Track-G operator micro-apps (6 deterministic CLI tools)",
  "LUC-NIM-1000-0584",
  "BUILD"
 ],
 "C6-R258": [
  "DISPROVEN",
  "integrated",
  "compute/dogfood-inputs/track-c/contactnotes/contactnotes.py",
  "selftest",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Contact-notes dogfood artifact (track-c)",
  "LUC-NIM-1000-0585",
  "BUILD"
 ],
 "C6-R259": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "free-compute-fabric/research/write_guard.py",
  "WriteGuardViolation",
  "git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN)",
  "Guarded JSON dump for research state files (write-guard)",
  "LUC-NIM-1000-0586",
  "BUILD"
 ],
 "C6-R260": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "free-compute-fabric/THROUGHPUT-24-7-PLAN.md",
  "trial",
  "git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN); model CUSTODY_BLOCKED, script internals absent from supplied excerpts",
  "Free-compute 'machine' research-maintenance loop (per-cycle attack / checkpoint / merge / report script families)",
  "LUC-NIM-1000-0587",
  "BUILD"
 ],
 "C6-R266": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/ctcc-router/worker.js",
  "otDeterministicBatchId",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified; claim verdicts use non-ternary PROPOSITION label (pinned)",
  "Heartbeat Merkle ingest + CoT event router (ctcc-router): shared-secret webhook routing, device batch ingest into D1 heartbeat_log with Merkle cascade and throttled KV latest-root, root/handshake inclusion proofs (proven/disproven + divergent leaf), OwnTracks receiver, ADD-only uid-deduped cot_events",
  "LUC-NIM-1000-0588",
  "BUILD"
 ],
 "C6-R267": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/translink-repeater/gtfsrt.js",
  "parseVehicleDescriptor",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "Dependency-free GTFS-Realtime protobuf decoder + TransLink repeater worker",
  "LUC-NIM-1000-0589",
  "BUILD"
 ],
 "C6-R268": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/evidence-w23-24/bkx079/proof-ledger/rs/src/main.rs",
  "cmd_checkpoint",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "Proof Ledger PL-1 CLI (Rust): evidence protocol with claim/assert/verify/status/history/audit/export/inspect subcommands, canonical-JSON envelopes, Ed25519 wsign sealing, incremental projections, organelle adapter, probe execution; exit codes 0/1/2/3/4/5 distinguish verified/verification-failed/usage/integrity/schema/probe-error",
  "LUC-NIM-1000-0590",
  "BUILD"
 ],
 "C6-R269": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/queue-exec-parts-w15-16/scratch-A/gis-ws/crates/pt-absurd/src/workflow.rs",
  "sticky_against_later_out_of_window_cancel",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "Human spend-intent cancel window (pt-absurd): WAL-first pending intents, recovery-key-only Ed25519 cancellations tethered to tx_hash+intent height, 10-finalized-block window with engine-stamped observed height, sticky cancel, deterministic TxOutcome replay",
  "LUC-NIM-1000-0591",
  "BUILD"
 ],
 "C6-R270": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-spine/src/lib.rs",
  "head_witness_detects_tail_truncation_on_open",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "Mneme spine (as-found snapshot): immutable content-hash raw store + ternary assertion graph store with required raw-span provenance and validity intervals, hash-chained sig-sealed receipt chain verified on open, head-witness anti-truncation chain, receipt-order assertion enumeration",
  "LUC-NIM-1000-0592",
  "BUILD"
 ],
 "C6-R271": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-rail/src/lib.rs",
  "settle_licensed_result",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "Mneme rail: cross-scope access adjudication with exactly-bounded single-use per-call tokens (jti = grant handle), replay-as-verdict token redemption, redemption state rebuilt by replaying verified per-scope receipt chains (not process memory); FHE payment leg is a typed Unbuilt stub",
  "LUC-NIM-1000-0593",
  "BUILD"
 ],
 "C6-R272": [
  "PROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-mcp/src/lib.rs",
  "require_granted_scopes",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "Mneme MCP surface: gate-first MCP service composing boot/manual_resolve/recall/file_fact over existing Mneme units, per-scope grant validation refusing whole multi-scope calls on any out-of-grant scope, recall manifests appended to the surface's own lucidota-receipt/1 envelope chain",
  "LUC-NIM-1000-0594",
  "BUILD"
 ],
 "C6-R273": [
  "PROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-backfill/src/lib.rs",
  "parse_observed_ms",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified; candidate_patch applies cleanly but REJECTED on inspection (adds unused use hex;), not applied - existing anchor verified instead",
  "Mneme backfill importer: bounded-slice read-only SQLite corpus import into a raw store with provenance refs (ouroboros:chunk:<id>), sha256 integrity refusal, exact reconciliation stored+replayed+refused == rows_read asserted before report",
  "LUC-NIM-1000-0595",
  "BUILD"
 ],
 "C6-R274": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/before-mcp/receipt.server.py",
  "_read_and_validate_journal",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "Pre-MCP stdio JSON-RPC servers (Python, stdlib-only): content-addressed receipt store with 18-check verify and provenance chaining; capability-scoped shell (argv allowlist python3/git/curl/jq, constructed env, unprivileged uid drop with truthful DEGRADED reporting); workspace-confined filesystem (no delete, 1 MiB bound); SSRF-guarded web fetch; read-only OwnTracks/lifelog reader with explicit data_source/status/coverage on every result",
  "LUC-NIM-1000-0596",
  "BUILD"
 ],
 "C6-R275": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/rfc-omega-002/competition/candidates/candidate-a/src/main.rs",
  "op_issue_instrument",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "RFC-Omega-002 competition: six candidate signed-SQLite record systems (canonical-JSON append-only rows, ADR-001 chain rule, Ed25519, TUF-profile deployment, stdio JSON-Lines governed adapter durable-before-response) plus a Python competition harness with workloads, gates, ground truth, and vulnerability reference",
  "LUC-NIM-1000-0597",
  "BUILD"
 ],
 "C6-R276": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/throughput/executor.py",
  "assemble_context",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "Throughput REDLINE executor + correction check-generation: per-provider RPM/TPM sliding-window governor with 429 park/failover (one retry), resumable step3-results.jsonl dispatch, and a deterministic correction pipeline (compile2/resolver/runner/detcheck) generating checks from corrections",
  "LUC-NIM-1000-0598",
  "BUILD"
 ],
 "C6-R277": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/scratch-verify-wave4-s1718/verify_all.py",
  "run_wo174_fixture",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "Destination-gate verifier ports (WO-088/166/167 et al.): typed Lease with per-field mismatch errors, trigger-shape-identical typed intents with occurrence-key replay suppression returning the original operation id, and a batch progress.txt crash-resume checkpoint (tmp+rename, sha-verified staged outputs)",
  "LUC-NIM-1000-0599",
  "BUILD"
 ],
 "C6-R278": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/queue-exec-parts-w15-16/scratch-E2/lib-001-a-star-search/src/lib.rs",
  "a_star_matches_dijkstra_with_zero_heuristic",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "Queue library build wave (aggregate, per-crate unverified): 98+ single-purpose Rust library crates built in one queue wave \u2014 a-star-search, a2c-classifier, abba-runner, adhkey-core/crypto/statement/store, admission-gate-v2, adversarial-auditcore, agent-attest, agent-pool, aggregate-view, akv-core/graph/llm, anonymization-router, assembly + assembly phases 1\u201315 + epic, atelier, automation-hook, backup-drill, backwards-lookup-engine, battery-truth, behavioral-anomaly, boot-check, briteideas-core, budgeted-episode, capital-velocity-index, cf-adapter, clockprobe, cognition-hidden-info/voting, command-gate, cs-* and cute-* families, dst-sim, and others",
  "LUC-NIM-1000-0600",
  "BUILD"
 ],
 "C6-R279": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/queue-exec-parts-w15-16/scratch-A/gis-ws/crates/pt-coin/src/lib.rs",
  "empty_tx_is_rejected",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "GIS workspace (aggregate, per-crate unverified): 19-crate Rust workspace \u2014 go-ontology, pt-absurd (recorded separately), pt-api, pt-bridge-matrix, pt-bridge-odin, pt-cli, pt-coin (nullifier/SpentSet confidential-spend core used by pt-absurd), pt-core, pt-db (cancel-window WAL compaction + CAS GC), pt-diff, pt-extract, pt-mcp, pt-oracle, pt-organelle-core, pt-rank, pt-receipts, pt-scrapers, pt-tracker, pt-trufflepig \u2014 plus variant copies in scratch-A2 (gis-tree, pt-oracle, pt-snitch, vancan, vancan-payout) and scratch-B2 (fourthwheel, q351, q352)",
  "LUC-NIM-1000-0601",
  "BUILD"
 ],
 "C6-R280": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/evidence-w17-18/lane-E-wizard-src-asfound-2026-11-24/store.rs",
  "insert_definition",
  "split evidence-* aggregate per harness with acceptance, or retire aggregate row (no single owner tree); model CUSTODY_BLOCKED excerpt-bound, harness sources present",
  "Evidence-stage one-off harnesses and probes (aggregate): per-wave drill/probe/harness scripts across evidence-w11-12\u2026w47-48 \u2014 wizard engine as-found (evidence-w17-18 lane-E: model/store/providers/engine/dsl), sdx-mcp server (evidence-w39-40, 396 lines Rust), matrix-send-location crate with stub-ingest tests (evidence-w31-32), replay-harness crate (evidence-w31-32), EXC/C2X/CCW queue-flush and ballot drills, capability-registry register generators (b2-capability-build gen_registers.py/build_fixtures.py)",
  "LUC-NIM-1000-0602",
  "BUILD"
 ],
 "C6-R282": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/guardwire/src/lib.rs",
  "r19_sibling_malformed_provenance_refuses_the_run",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Scenario wire (every kernel primitive on one governed wire; frozen ten scenarios)",
  "LUC-NIM-1000-0603",
  "BUILD"
 ],
 "C6-R288": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/guardwire-graph/tests/lane_c_integration.rs",
  "c1_r065_r286_r288_dispatcher_refuses_without_config",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Executable manual policy (generated-manual clause set compiled + digest-pinned; dispatcher predicate enforcement)",
  "LUC-NIM-1000-0604",
  "BUILD"
 ],
 "C6-R291": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/guardwire-graph/src/toolerr.rs",
  "agent_projection_never_carries_developer_fields",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Provider error adapter tables (per-provider status normalization + shared kind/retry derivation + Retry-After parsing)",
  "LUC-NIM-1000-0605",
  "BUILD"
 ],
 "C6-R296": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "abolish-bureaucracy/starve/governance-loop/governance_loop.py",
  "resolve_production_signature",
  "production signed-pack activation not executed: wsig signing operator-held (Zack); governance-loop source present non-git",
  "eBPF-Jev fixed-point model pack \u2014 S8 dynamic governance loop (signed pack, lease-scoped activation, deterministic gate, drift escalation)",
  "LUC-NIM-1000-0606",
  "BUILD"
 ],
 "C4-R001": [
  "PROVEN",
  "integrated-blocker-receipt",
  "organelles/crates/organelle-host/src/authority.rs",
  "single_use_stays_spent_across_restart_with_durable_store",
  "operator gate: Zack chooses per-boot key vs operator-held stable key+FileReplayStore custody/rotation; BUILD negative controls in organelle-host nim296_rows1_4 tests precedent",
  "GrantAuthority (HMAC grant mint/verify, single-use replay cache)",
  "LUC-NIM-1000-0621",
  "BREAK"
 ],
 "C4-R002": [
  "PROVEN",
  "integrated",
  "organelles/crates/organelle-host/src/lib.rs",
  "EgressPolicy",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Host invocation pipeline (binding, egress gate, write-path resolution, one receipt per path incl. denials)",
  "LUC-NIM-1000-0626",
  "BREAK"
 ],
 "C4-R003": [
  "PROVEN",
  "integrated",
  "organelles/crates/organelle-host/src/receipt_log.rs",
  "mid_file_invalid_utf8_refuses_recovery_without_modifying_file",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "ORL1 durable receipt log (fsync-before-id, torn-tail repair, anchor rewind detection)",
  "LUC-NIM-1000-0624",
  "BREAK"
 ],
 "C4-R004": [
  "PROVEN",
  "integrated",
  "organelles/crates/organelle-host/src/receipt_log.rs",
  "mid_file_invalid_utf8_refuses_recovery_without_modifying_file",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Host group-commit batch API + EffectStateLog (host mirror of fabric DurableEffectLog)",
  "LUC-NIM-1000-0619",
  "BREAK"
 ],
 "C4-R005": [
  "PROVEN",
  "integrated-blocker-receipt",
  "organelles/crates/ref-keystore/src/keystore.rs",
  "malformed_nonce_length_errors_instead_of_panicking",
  "operator gate: Zack key-custody/rotation decision for production keystore",
  "Keystore (Ed25519 seeds, Argon2id+XChaCha20-Poly1305 at rest, AAD-bound entries)",
  "LUC-NIM-1000-0638",
  "BREAK"
 ],
 "C4-R007": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/organelle-manifest/src/lib.rs",
  "row7_unsupported_keyword_refused_and_new_keywords_enforced",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Manifest law (fail-closed manifest + input-schema validation, canonical JSON #4)",
  "LUC-NIM-1000-0610",
  "BREAK"
 ],
 "C4-R008": [
  "PROVEN",
  "integrated",
  "organelles/crates/organelle-typed/src/lib.rs",
  "dispatch_native_end_to_end",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Typed dispatcher (GO-50 staged dispatch: envelope\u2192manifest+lock\u2192PT Coin\u2192oracle\u2192govern\u2192host\u2192read-back)",
  "LUC-NIM-1000-0627",
  "BREAK"
 ],
 "C4-R009": [
  "PROVEN",
  "integrated-blocker-receipt",
  "organelles/crates/organelle-typed/src/lib.rs",
  "f6_dispatch_to_discovery_only_codon_refused_without_execution",
  "production RoleStateOracle/GovernAuthorizer impls absent (test doubles only, GAP F4-G1/G2); prerequisite: production impls + BUILD negative controls against them",
  "Extension seams with NO production implementation: PtCoinAdmission / RoleStateOracle / GovernAuthorizer",
  "LUC-NIM-1000-0628",
  "BREAK"
 ],
 "C4-R010": [
  "PROVEN",
  "integrated",
  "organelles/crates/organelle-equivalence/src/lib.rs",
  "typed_matrix_rejects_missing_receipts_without_replaying_calls",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Equivalence harness (multi-surface differential: host vs MCP vs REST vs unix, receipt-payload comparison)",
  "LUC-NIM-1000-0634",
  "BREAK"
 ],
 "C4-R011": [
  "PROVEN",
  "integrated",
  "organelles/crates/surface-mcp/src/lib.rs",
  "f6_typed_capabilities_smuggled_are_stripped",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "MCP surface (data-driven tool generation from Host manifests)",
  "LUC-NIM-1000-0631",
  "BREAK"
 ],
 "C4-R012": [
  "PROVEN",
  "integrated",
  "organelles/crates/surface-rest/src/lib.rs",
  "framing_oversize_body_rejected_413_not_truncated",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "REST surface (hand-rolled std HTTP/1.1, OpenAPI from manifests)",
  "LUC-NIM-1000-0632",
  "BREAK"
 ],
 "C4-R013": [
  "PROVEN",
  "integrated",
  "organelles/crates/surface-unix/src/lib.rs",
  "caller_supplied_capabilities_rejected",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Unix-socket surface (deny_unknown_fields wire protocol)",
  "LUC-NIM-1000-0633",
  "BREAK"
 ],
 "C4-R014": [
  "PROVEN",
  "integrated",
  "organelles/crates/ref-policy-gate/src/lib.rs",
  "signed_revision_admission_and_tamper_denial",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Policy gate (caller-supplied policy data, no presets by doctrine)",
  "LUC-NIM-1000-0629",
  "BREAK"
 ],
 "C4-R018": [
  "PROVEN",
  "integrated",
  "organelles/crates/ref-replay-registry/src/lib.rs",
  "first_registers_second_replays_with_original_record",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Replay registry (atomic single-use seal registry, TTL/capacity, fail-closed saturation)",
  "LUC-NIM-1000-0622",
  "BREAK"
 ],
 "C4-R019": [
  "PROVEN",
  "integrated",
  "organelles/crates/ref-lease-queue/src/lib.rs",
  "config_validation_refuses_unstated_or_impossible_knobs",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Lease queue \u2014 CAS claim with content-derived fencing token (the estate's real fencing mechanism)",
  "LUC-NIM-1000-0623",
  "BREAK"
 ],
 "C4-R021": [
  "PROVEN",
  "integrated-blocker-receipt",
  "organelles/crates/ref-credential-broker/src/lib.rs",
  "unprovisioned_organelle_fails_closed",
  "operator gate: Zack key-custody decision for production credentials behind broker",
  "Credential broker (header-only secret placement, scoped single-purpose grants, caller-bearing receipts)",
  "LUC-NIM-1000-0639",
  "BREAK"
 ],
 "C4-R030": [
  "PROVEN",
  "integrated",
  "organelles/crates/ref-verified-context/tests/compose.rs",
  "forged_verdict_signed_by_keystore_verifies_and_tamper_fails",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; candidate_patch applies cleanly but REJECTED on inspection (removes pub export verify_signed_verdict_bound_pinned), not applied - existing anchor verified instead",
  "Verified context + signed verdicts (Ed25519 verified BEFORE parsing)",
  "LUC-NIM-1000-0607",
  "BREAK"
 ],
 "C4-R036": [
  "PROVEN",
  "integrated-blocker-receipt",
  "organelles/crates/ref-model-call-live/src/lib.rs",
  "stream_drivers_and_whole_body_drivers_refuse_each_others_shapes",
  "live model qualification UNKNOWN: requires authorized NIM fire, forbidden in this lane (no firing); pin-contract source present",
  "Model call live (pin contract: substitution NEVER silent)",
  "LUC-NIM-1000-0617",
  "BREAK"
 ],
 "C4-R038": [
  "PROVEN",
  "integrated",
  "lucidota-core/src/fleet.rs",
  "startup_deadline_flags_blocked_startup_despite_fresh_heartbeats",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Fleet supervisor fencing (incarnation epoch token)",
  "LUC-NIM-1000-0642",
  "BREAK"
 ],
 "C4-R039": [
  "PROVEN",
  "integrated",
  "lucidota-core/src/gate.rs",
  "verified_true_unresolvable_pointer_stays_unknown",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Claim gate (trinary verdict; trusts caller-set verified flag by design)",
  "LUC-NIM-1000-0643",
  "BREAK"
 ],
 "C4-R040": [
  "PROVEN",
  "integrated",
  "lucidota-core/src/correction.rs",
  "tampered_prev_link_breaks_chain",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Correction store (append-only hash-chained JSONL)",
  "LUC-NIM-1000-0644",
  "BREAK"
 ],
 "C4-R041": [
  "PROVEN",
  "integrated",
  "lucidota-core/src/receipt.rs",
  "blank_evidence_refuses_handoff",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Audit handoff (honestly unsigned)",
  "LUC-NIM-1000-0645",
  "BREAK"
 ],
 "C4-R042": [
  "PROVEN",
  "integrated",
  "proof-ledger/rs/src/ledger.rs",
  "lock_exclusive",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "PL ledger append (flock + tail re-read + single write + fsync; unkeyed chain)",
  "LUC-NIM-1000-0635",
  "BREAK"
 ],
 "C4-R043": [
  "PROVEN",
  "integrated",
  "proof-ledger/rs/src/envelope.rs",
  "malformed_prev_hash_rejected_at_wrap",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "PL envelope signing (lucidota-receipt/1, HMAC-SHA256, algorithm-agile)",
  "LUC-NIM-1000-0654",
  "BREAK"
 ],
 "C4-R044": [
  "DISPROVEN",
  "integrated",
  "proof-ledger/rs/src/canon.rs",
  "u64_beyond_i64_rejected",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "PL canonical JSON (canonicalization #1; floats rejected, i64-bounded)",
  "LUC-NIM-1000-0655",
  "BREAK"
 ],
 "C4-R046": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "proof-ledger/rs/src/projection.rs",
  "replay_isolates_malformed_records",
  "model content is malformed JSON (unparseable, pinned by probe); prerequisite: authorized refire or content-repair adjudication of claims (no firing in this lane); same-row source+anchor present",
  "PL projection (RFC 6902 patch engine; unsigned continuity checkpoint)",
  "LUC-NIM-1000-0657",
  "BREAK"
 ],
 "C4-R049": [
  "PROVEN",
  "integrated",
  "dispatch-fabric/crates/fabric-dispatch/src/idem.rs",
  "mid_file_invalid_utf8_refuses_recovery_without_modifying_file",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "DurableEffectLog (fsync'd effect idempotency: reserve-before-effect, confirm-only exit from UNKNOWN)",
  "LUC-NIM-1000-0625",
  "BREAK"
 ],
 "C4-R050": [
  "PROVEN",
  "integrated",
  "dispatch-fabric/crates/fabric-dispatch/src/orphan.rs",
  "overflow_and_existing_next_attempt_fail_closed",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Orphan recovery (lease-based, CAS via DurableState trait)",
  "LUC-NIM-1000-0616",
  "BREAK"
 ],
 "C4-R051": [
  "PROVEN",
  "integrated",
  "dispatch-fabric/crates/fabric-records/src/receipts.rs",
  "forged_commit_frame_without_evidence_mints_no_receipt_on_reopen",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "ReceiptStore (WAL commit protocol; commit requires \u22651 evidence ref)",
  "LUC-NIM-1000-0615",
  "BREAK"
 ],
 "C4-R061": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/guardwire-graph/src/lib.rs",
  "assembly_fails_when_promotion_capability_names_unknown_or_revoked_principal",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Host boundary (principal registry + grant issue/verify + ceilings)",
  "LUC-NIM-1000-0646",
  "BREAK"
 ],
 "C4-R062": [
  "PROVEN",
  "integrated",
  "organelles/crates/guardwire-graph/src/injection.rs",
  "crash_between_reserve_and_confirm_leaves_reserved_unknown_and_retry_never_reperforms",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Injection seam (durable effect reservation around engine injection)",
  "LUC-NIM-1000-0647",
  "BREAK"
 ],
 "C4-R063": [
  "PROVEN",
  "integrated",
  "organelles/crates/guardwire-graph/src/merge.rs",
  "existing_artifact_cited_under_the_wrong_class_is_not_applied",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Merge seam (Governor behind kernel PromotionGate; claim-reconciler-STYLE evidence resolution)",
  "LUC-NIM-1000-0648",
  "BREAK"
 ],
 "C4-R064": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "organelles/crates/guardwire-graph/src/receipts.rs",
  "tampering_with_any_of_the_five_h06_fields_fails_verification_naming_the_record",
  "model content is malformed JSON (unparseable, pinned by probe); prerequisite: authorized refire or content-repair adjudication of claims (no firing in this lane); same-row source+anchor present",
  "Receipt flow (ONE PL chain for the composition; hardcoded actor constant)",
  "LUC-NIM-1000-0649",
  "BREAK"
 ],
 "C4-R065": [
  "PROVEN",
  "integrated",
  "organelles/crates/guardwire-graph/src/bin/dispatcher.rs",
  "absent_graph_refused_fixture_dev_only_config_wins",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Production dispatcher (only production-path binary in the neighborhood)",
  "LUC-NIM-1000-0650",
  "BREAK"
 ],
 "C4-R069": [
  "PROVEN",
  "integrated-blocker-receipt",
  "litebox-organelle-host/src/receipt.rs",
  "census_unavailable_needs_reason_and_observed_measured_passes",
  "litebox_shim_linux path dep does not compile (E0433 path::Arg, outside owner); fix import/pin then cargo test --offline -j1 --test nim296_rows66_71",
  "run_receipt_census_schema",
  "LUC-NIM-1000-0613",
  "BREAK"
 ],
 "C4-R077": [
  "PROVEN",
  "integrated",
  "eventd/backups/pre-patch-20261123T094329Z/resource-governor.sh",
  "GRIEF_LINE",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "oom_resource_governor",
  "LUC-NIM-1000-0608",
  "BREAK"
 ],
 "C4-R087": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-core/src/gate.rs",
  "reproducible_obligation_without_registered_checker_fails_closed",
  "Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA; DECISION-REPORT.md) + git custody landing",
  "completion_gate",
  "LUC-NIM-1000-0651",
  "BREAK"
 ],
 "C4-R088": [
  "PROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-core/src/identity.rs",
  "reregister_after_revoke_is_rejected_and_revocation_sticks",
  "Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA; DECISION-REPORT.md) + git custody landing",
  "principal_key_registry",
  "LUC-NIM-1000-0652",
  "BREAK"
 ],
 "C4-R221": [
  "PROVEN",
  "integrated",
  "compute/registry.py",
  "_resolve_component",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Source registry with evidence-gated measured capabilities + hard-constraint feasibility filter",
  "LUC-NIM-1000-0611",
  "BREAK"
 ],
 "C4-R227": [
  "PROVEN",
  "integrated-blocker-receipt",
  "compute/recovery.py",
  "recover_chained_log",
  "startup recovery admission gate absent: recovery procedures exist but nothing blocks production admission until logs/effects/budget reconciled; prerequisite: implement+wire startup gate with SIGKILL-transition proofs",
  "Crash recovery procedures for chained logs, dispatches, and budget locks",
  "LUC-NIM-1000-0618",
  "BREAK"
 ],
 "C4-R229": [
  "DISPROVEN",
  "integrated",
  "compute/independent_verifier.py",
  "_check_evidence_complete",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing mechanism/negative-control anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Independent verifier for the governor claim (separate re-derivation of the 11 gates)",
  "LUC-NIM-1000-0612",
  "BREAK"
 ],
 "C4-R263": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/exchange/worker.js",
  "recordEnvelopeRejection",
  "rollback-only snapshot DISPROVEN as current source; factory-takeover not git - prerequisite: git custody + current-source landing; envelope verify path absent from rollback snapshot",
  "Sealed-envelope ingest with durable replay arbitration and claim binding: lucidota-receipt/1 envelope verification, D1 seal_registry INSERT..ON CONFLICT arbiter (1h TTL, fail-closed when full/unavailable), envelope\u2194request claim-context binding, fail-closed rejection audit table",
  "LUC-NIM-1000-0609",
  "BREAK"
 ],
 "C4-R264": [
  "PROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/exchange/worker.js",
  "recordEnvelopeRejection",
  "rollback-only snapshot DISPROVEN as current source; factory-takeover not git - prerequisite: git custody + current-source landing; distinct-authenticated-witness binding UNKNOWN",
  "Exchange ballots: quorum voting with ternary verdicts (+1|0|-1), ballot_policy (majority, deadline_s, tie\u2192unknown), distinct-witness disproof corroboration that fails dependent deferred jobs and releases their leases",
  "LUC-NIM-1000-0614",
  "BREAK"
 ],
 "C4-R281": [
  "PROVEN",
  "integrated",
  "organelles/crates/ref-guards/src/packet.rs",
  "packet_verifies_under_its_own_set_and_fails_the_next_with_mismatch",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Decision kernel (grant-sealed packet mint/verify, clause-set pinning, pipeline stages, taint, budgets)",
  "LUC-NIM-1000-0630",
  "BREAK"
 ],
 "C4-R285": [
  "PROVEN",
  "integrated",
  "organelles/crates/guardwire-graph/src/receipts.rs",
  "tampering_with_any_of_the_five_h06_fields_fails_verification_naming_the_record",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Publication fencing (durable intent-before-effect: PL publication_intent + fence scan + reconcile)",
  "LUC-NIM-1000-0636",
  "BREAK"
 ],
 "C4-R286": [
  "PROVEN",
  "integrated",
  "organelles/crates/guardwire-graph/tests/lane_c_integration.rs",
  "c1_r065_r286_r288_dispatcher_refuses_without_config",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Production posture (host-config governor_policy enforces PERMISSION-01; fail-closed production defaults)",
  "LUC-NIM-1000-0640",
  "BREAK"
 ],
 "C4-R289": [
  "PROVEN",
  "integrated",
  "organelles/crates/guardwire-graph/src/receipts.rs",
  "tampering_with_any_of_the_five_h06_fields_fails_verification_naming_the_record",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Durable work leases + governed cancellation (workrun/cancel seam: worklease composition over ref-lease-queue, termination_verified receipts)",
  "LUC-NIM-1000-0637",
  "BREAK"
 ],
 "C4-R294": [
  "PROVEN",
  "integrated",
  "organelles/crates/guardwire-graph/src/bin/dispatcher.rs",
  "absent_graph_refused_fixture_dev_only_config_wins",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "CATE hook contract (Access/Pre/Post hooks with per-hook failure_mode as stated policy data)",
  "LUC-NIM-1000-0641",
  "BREAK"
 ],
 "C4-R295": [
  "PROVEN",
  "integrated",
  "organelles/crates/organelle-manifest/src/lib.rs",
  "row7_unsupported_keyword_refused_and_new_keywords_enforced",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Versioned tool identity (ToolIdentity name@version + derived SHA-256 digest; host registration pinning)",
  "LUC-NIM-1000-0620",
  "BREAK"
 ]
}
CITE_PINNED = {"C6-R247", "C6-R276", "C6-R280"}
PATCH_PINNED = {"C4-R030", "C6-R273"}  # apply cleanly, rejected on inspection
UNPARSEABLE = {"C4-R046", "C4-R064"}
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
    if len(T) != 83: errs.append(f"table={len(T)} != 83")
    if Counter(v[7] for v in T.values()) != Counter({"BUILD": 34, "BREAK": 49}):
        errs.append("phase split != BUILD34/BREAK49")
    if Counter(v[1] for v in T.values()) != Counter({"integrated": 51, "integrated-blocker-receipt": 32}):
        errs.append(f"status split {Counter(v[1] for v in T.values())} != 51/32")
    if Counter(v[0] for v in T.values()) != Counter({"PROVEN": 43, "DISPROVEN": 38, "UNKNOWN": 2}):
        errs.append(f"adjudication split {Counter(v[0] for v in T.values())} != 43/38/2")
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
            ("ledger cycle", slot["cycle"] == ("6" if phase == "BUILD" else "4")),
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
                    if r.returncode != 0:
                        errs.append(f"{cid} patch no longer applies: rejected-patch pin stale, re-adjudicate")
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
    print(f"slots=83 (C6 BUILD final 34 + C4 BREAK 49) statuses={dict(Counter(v[1] for v in T.values()))} "
          f"adjudication={dict(Counter(v[0] for v in T.values()))}")
    print(f"checks={checks} errors={len(errs)}")
    for e in errs: print("ERR", e)
    sys.exit(1 if errs else 0)
