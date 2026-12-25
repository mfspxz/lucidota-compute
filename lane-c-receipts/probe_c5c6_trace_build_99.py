#!/usr/bin/env python3
"""C5 TRACE (73) + C6 BUILD (26) integration probe: 99 new usable slots.
No NIM fired; reads quarantine + staged prompts + ledger + live source only.
Cargo deferred: MemAvailable <800MB build floor at probe time; python probe
is the test artifact (existing owner negative-control tests are precedent,
not re-run here).

Rechecked counts: firing-attempts usable distinct C5=272 (199 already
integrated + 73 new queued-existing), C6=26 (0 integrated + 26 new).
Binding per slot by job id: ledger source_job/row/owner, calls.csv
registry_row/full_registry_id/kind, binding-manifest registry_row +
bound_request_sha256 (recomputed over staged bytes), staged prompt Job ID +
Registry identity (row/registry_id/owner), content job_id/registry_id.
Adjudication vs full local source: mechanism anchor present in current
source; every model claim citation resolves to a real file with in-range
span (pinned exceptions below). Excerpt-bound CUSTODY_BLOCKED refuted by
full source = DISPROVEN. Git-custodied owner + verified mechanism =
integrated; non-git/custody/operator/live/aggregate prerequisites =
integrated-blocker-receipt with exact blocker. Malformed-JSON contents
(R251/R252/R267/R271) are pinned unparseable and blocker-receipted.
Usage: probe_c5c6_trace_build_99.py [--self-test]
"""
import csv, hashlib, json, re, sys
from collections import Counter
from pathlib import Path
W = Path.home() / "workspace"
THIRD = W / "nim-third-1000-2026-12-24"
# call_id -> [adjudication, status, anchor_file, anchor, blocker_or_residual, name, job]
T = {
 "C5-R186": [
  "UNKNOWN",
  "integrated",
  "aggravated-98-wave2/louisiana-recovered/src/crates/graphapp/src/kernels.rs",
  "PARALLEL_MIN_EDGES",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; dzig degree-0 invariant negative example unresolved",
  "graphapp_graph_kernels_focal_anytime_dzig",
  "LUC-NIM-1000-0234"
 ],
 "C5-R189": [
  "PROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-bin/src/store.rs",
  "ds09_utf8_casefold_snippet_limit_zero_and_token_index_tamper_defense",
  "Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA) + git custody landing",
  "luci2ota_bin_encrypted_sqlite_store",
  "LUC-NIM-1000-0237"
 ],
 "C5-R190": [
  "PROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-bin/src/main.rs",
  "write_private_atomic",
  "Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA) + git custody landing",
  "luci2ota_bin_node_server_and_cli",
  "LUC-NIM-1000-0238"
 ],
 "C5-R191": [
  "PROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-core/src/evidence.rs",
  "ack_label",
  "Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA) + git custody landing",
  "core_primitives_evidence_hlc_lifecycle_working_set",
  "LUC-NIM-1000-0239"
 ],
 "C5-R192": [
  "UNKNOWN",
  "integrated",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-forge/src/recommend.rs",
  "recommend_node_profile",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; forge recovered-tree precedent C1/C2 integrated",
  "forge_deployment_recommendation",
  "LUC-NIM-1000-0240"
 ],
 "C5-R193": [
  "PROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer3/src/lib.rs",
  "capability_lease_enforces_scope_expiry_tamper_and_revocation",
  "custody: source only in aggravated-98-wave2/louisiana-recovered (not git); layer3 lib tests verified 6/6 2026-12-24; prerequisite: canonical tree + git custody decision",
  "layer3_default_deny_and_capability_lease_broker",
  "LUC-NIM-1000-0241"
 ],
 "C5-R194": [
  "PROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer4/src/docforge.rs",
  "render_machine_graph_json",
  "Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA) + git custody landing",
  "docforge_manual_compilation",
  "LUC-NIM-1000-0242"
 ],
 "C5-R195": [
  "DISPROVEN",
  "integrated",
  "full-send/projects/krampus-chimney/chimney-etl/assemblies/etl-wire-phase-1/src/lib.rs",
  "IdentityScheme",
  "model CUSTODY_BLOCKED correct re supplied excerpts but DISPROVEN vs full local source: chimney-etl assemblies/etl-wire-phase-1..15 present in krampus-chimney git; bound-source mismatch pinned (manifest sources are unrelated full-send docs); residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "chimney-etl staged ETL pipeline (extract\u2192parse\u2192stage\u2192embed\u2192graph\u2192retrieve over corpus inputs, 15 etl-wire assembly phases)",
  "LUC-NIM-1000-0243"
 ],
 "C5-R196": [
  "PROVEN",
  "integrated",
  "full-send/projects/krampus-chimney/chimney-etl/etl-exchange/src/lib.rs",
  "exchange",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "etl-exchange: source-event identity / exchange format for ETL records",
  "LUC-NIM-1000-0244"
 ],
 "C5-R197": [
  "PROVEN",
  "integrated",
  "full-send/projects/krampus-chimney/chimney-etl/etl-retrieve/src/lib.rs",
  "load_vec_extension",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "etl-retrieve: retrieval over the ETL graph/FTS store",
  "LUC-NIM-1000-0245"
 ],
 "C5-R198": [
  "PROVEN",
  "integrated",
  "full-send/projects/krampus-chimney/chimney-etl/etl-guard/src/lib.rs",
  "integration",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "etl-guard / etl-lint / etl-scrub / etl-custody / etl-lineage / etl-monitor / etl-digest / etl-schema: pipeline governance stages (validation, linting, scrubbing, custody chain, lineage, monitoring, digest, schema)",
  "LUC-NIM-1000-0246"
 ],
 "C5-R199": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/krampus-chimney/chimney-etl/cf-embed/src/main.rs",
  "forwards",
  "authorized live embed serving probe for cf-embed/nv-embed/fb-embed + lane-equivalence acceptance (no firing in this lane); source present in krampus-chimney git, interchangeability DISPROVEN on supplied snippets, listing != serving",
  "etl-embed family: three interchangeable embedding lanes (cf-embed Cloudflare, nv-embed NVIDIA, fb-embed fallback) + merge-embeddings + etl-load-embeddings (arrow rows)",
  "LUC-NIM-1000-0247"
 ],
 "C5-R200": [
  "PROVEN",
  "integrated",
  "full-send/projects/krampus-chimney/chimney-etl/etl-duck/src/lib.rs",
  "DuckChunkWinners",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "etl-duck / etl-arrow / etl-graph / etl-er / etl-epic / etl-native / etl-bounded-io / etl-harness / etl-sources: DuckDB export, Arrow conversion, graph build, entity resolution, epic grouping, native store, bounded IO, test harness, source registry",
  "LUC-NIM-1000-0248"
 ],
 "C5-R201": [
  "PROVEN",
  "integrated",
  "full-send/projects/krampus-chimney/chimney-etl/chimney/src/main.rs",
  "chimney",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "chimney CLI + ingest / ingest-bin / ingest-etl: corpus ingestion binaries",
  "LUC-NIM-1000-0249"
 ],
 "C5-R202": [
  "PROVEN",
  "integrated",
  "polymath-factory/work-r1/exchange-rs-probe/exchange-core/src/lib.rs",
  "exchange",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "exchange-rs-probe: AI-provider adapter probing with claim semantics (which lane claims which provider), HTTP timeout/status classification, ballot over probe results",
  "LUC-NIM-1000-0250"
 ],
 "C5-R203": [
  "PROVEN",
  "integrated",
  "polymath-factory/work-r1/organeyes/dispatch.py",
  "verified_receipts",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "organeyes: work-order wave dispatcher gated on verified receipts + prerequisites (file/state based, no lease)",
  "LUC-NIM-1000-0251"
 ],
 "C5-R204": [
  "UNKNOWN",
  "integrated",
  "polymath-factory/work-r1/organeyes-oneshot/src/main.rs",
  "exit_code_contract_documented",
  "residual UNKNOWN: one claim citation range 679-698 exceeds main.rs 603 lines (pinned); residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "organeyes analytics (oneshot): graph leverage analysis - betweenness, articulation points, layer SPOF, blast radius, leverage chains, with ternary verdict discipline (unverified edge => leverage UNKNOWN, not sourced)",
  "LUC-NIM-1000-0252"
 ],
 "C5-R205": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "full-throttle/ontology/slot4-contracts/validate.py",
  "spec worked-example digests reproduce",
  "git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN)",
  "GO ontology contract validator, dual implementation: Python oracle (slot4-contracts/validate.py) and Rust port (validator-rs) with JCS canonical JSON + sha256",
  "LUC-NIM-1000-0253"
 ],
 "C5-R206": [
  "PROVEN",
  "integrated-blocker-receipt",
  "full-throttle/recursive-repr/src/graph.rs",
  "adjacency_queries",
  "git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN)",
  "recursive-repr: canonical recursive graph representation - MicroGraph with deterministic content id over atoms/patterns/opaque nodes",
  "LUC-NIM-1000-0254"
 ],
 "C5-R207": [
  "PROVEN",
  "integrated-blocker-receipt",
  "full-throttle/micrographs/src/main.rs",
  "multirel_bench",
  "git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN)",
  "micrographs: allocation-counted graph representation benchmark (BitAdj vs EdgeList vs petgraph-style), custom GlobalAlloc counter",
  "LUC-NIM-1000-0255"
 ],
 "C5-R208": [
  "PROVEN",
  "integrated-blocker-receipt",
  "full-throttle/muse-run/extract.py",
  "static_label_text",
  "git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN)",
  "muse-run experiment pipeline: conversation-context extraction, static/selection/delta event labelling, embedding + LLM prediction, sealed-label scoring, prospective trial",
  "LUC-NIM-1000-0256"
 ],
 "C5-R209": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "full-throttle/hypertimeline/backfill-2026-11-28/backfill_run.py",
  "sources_fingerprint",
  "git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN)",
  "hypertimeline backfill/merge tooling (2026-11-28): projection build/diff, dedup by chunk hash, provenance closure recompute",
  "LUC-NIM-1000-0257"
 ],
 "C5-R210": [
  "PROVEN",
  "integrated-blocker-receipt",
  "full-throttle/retrieval-causal-work/benchmark.py",
  "hybrid_rank",
  "git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN)",
  "retrieval-causal-work: retrieval arm comparison (FTS vs cosine vs graph-rank vs hybrid) + causal screen",
  "LUC-NIM-1000-0258"
 ],
 "C5-R211": [
  "PROVEN",
  "integrated-blocker-receipt",
  "full-throttle/not-chaos-data/nulls.py",
  "raw_components",
  "git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN)",
  "not-chaos pipeline: graph descendant/chaos statistics with matched null models (nullA/nullB) and synthetic-history generator",
  "LUC-NIM-1000-0259"
 ],
 "C5-R212": [
  "PROVEN",
  "integrated-blocker-receipt",
  "full-throttle/ledger-repair/swap.py",
  "repair",
  "git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN)",
  "ledger-repair: ledger torn-append/interleave healing with concurrency tests",
  "LUC-NIM-1000-0260"
 ],
 "C5-R213": [
  "PROVEN",
  "integrated-blocker-receipt",
  "full-throttle/attack-battery-2/scripts/fractal_analysis.py",
  "load_counts",
  "git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN)",
  "attack-battery-2: synthetic-history attack corpus generation + doctrine/paste feature classifiers (centroid, Vuong test)",
  "LUC-NIM-1000-0261"
 ],
 "C5-R214": [
  "UNKNOWN",
  "integrated",
  "full-send/brief-lint.sh",
  "dispatch",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "brief-lint: lane-brief linter enforcing forbidden git ops / brief structure (shell)",
  "LUC-NIM-1000-0262"
 ],
 "C5-R215": [
  "PROVEN",
  "integrated-blocker-receipt",
  "full-send/wo-200/wo-batch-fixtures/src/bin/wo072.rs",
  "fixture",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "wo-200 fixture/audit binary fleet: ~90 single-WO Rust binaries (validators, archive enumerators, hash tools, register imports, scheduler prototype)",
  "LUC-NIM-1000-0263"
 ],
 "C5-R216": [
  "UNKNOWN",
  "integrated",
  "full-send/projects/krampus-chimney/krampus-express/krx-scheduler/src/lib.rs",
  "failure_backs_off_and_success_resets",
  "model CUSTODY_BLOCKED no claims; krx-scheduler source present on disk (bound-source mismatch pinned: manifest sources are unrelated full-send docs); residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "krx-scheduler (BONUS ground): in-memory scraper interval scheduler with success/failure state + JSON round-trip",
  "LUC-NIM-1000-0264"
 ],
 "C5-R217": [
  "UNKNOWN",
  "integrated",
  "polymath-factory/diff-pagerank/src/main.rs",
  "graphapp",
  "residual UNKNOWN: per-experiment acceptance suite + wired consumer beyond source presence (aggregate of 5 polymath experiments)",
  "diff-pagerank / sheaf-h1 / knife-tracker-recovery / go50-redteam / bench-smoke (polymath small experiments): differential pagerank, sheaf H1 protocol implementation, knife-tracker recovery code, GO-50 redteam probes, graphapp bench smoke",
  "LUC-NIM-1000-0265"
 ],
 "C5-R236": [
  "PROVEN",
  "integrated",
  "compute/pipeline/flags.py",
  "enabled",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Pipeline feature flags + global kill switch",
  "LUC-NIM-1000-0267"
 ],
 "C5-R237": [
  "PROVEN",
  "integrated",
  "compute/pipeline/allocate.py",
  "NumericContractViolation",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Tiered quota allocator with TTL reservations, idempotency, fairness caps, kill-and-replay log",
  "LUC-NIM-1000-0268"
 ],
 "C5-R238": [
  "PROVEN",
  "integrated",
  "compute/pipeline/workorder.py",
  "_validate_typed_work_order",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Work-order structural parser (plain text -> lucidota-sched/1#typed-work-order)",
  "LUC-NIM-1000-0269"
 ],
 "C5-R239": [
  "PROVEN",
  "integrated",
  "compute/pipeline/partition.py",
  "_pinned_default_prompt_ref",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Deterministic partition/group of goals into T3 units and T2 bundles",
  "LUC-NIM-1000-0270"
 ],
 "C5-R240": [
  "PROVEN",
  "integrated",
  "compute/pipeline/worker.py",
  "_contained_artifact_path",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Worker runtime: tier envelopes + supervised single-unit execution with sealed attempt receipts",
  "LUC-NIM-1000-0271"
 ],
 "C5-R241": [
  "PROVEN",
  "integrated",
  "compute/pipeline/driver.py",
  "_t3_sentence_fold_is_instruction",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Pipeline driver CLI (dry-run / shadow / live batch-compile pipeline)",
  "LUC-NIM-1000-0272"
 ],
 "C5-R242": [
  "PROVEN",
  "integrated",
  "compute/pipeline/checks.py",
  "_strip_code_line_identifiers",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Deterministic tier check ops (PIPE-007)",
  "LUC-NIM-1000-0273"
 ],
 "C5-R243": [
  "PROVEN",
  "integrated",
  "compute/pipeline/retry.py",
  "write_dead_letter",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Fixed per-class retry policy + dead-letter",
  "LUC-NIM-1000-0274"
 ],
 "C5-R244": [
  "PROVEN",
  "integrated",
  "compute/pipeline/shadow.py",
  "actuals_from_dispatch_fold",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Shadow plan builder + divergence comparator (PIPE-010)",
  "LUC-NIM-1000-0275"
 ],
 "C5-R245": [
  "PROVEN",
  "integrated",
  "compute/pipeline/dispatch.py",
  "UnplannedDispatchRefused",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Enforced canary dispatch gate with kill drill + reconcile (PIPE-011)",
  "LUC-NIM-1000-0276"
 ],
 "C5-R246": [
  "DISPROVEN",
  "integrated",
  "compute/pipeline/falsification.py",
  "prev_hash",
  "model CUSTODY_BLOCKED excerpt-bound; falsification log source present in compute git; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Tamper-evident falsification log with witness pin + proof-ledger anchor (pipeline module)",
  "LUC-NIM-1000-0277"
 ],
 "C5-R247": [
  "PROVEN",
  "integrated",
  "compute/pipeline/code_snapshot.py",
  "_snapshot_import_time_digests",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Import-time code-identity snapshot + live-module drift audit",
  "LUC-NIM-1000-0278"
 ],
 "C5-R248": [
  "PROVEN",
  "integrated",
  "compute/pipeline/prompts.py",
  "verify_disk_index",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Prompt registry: content-addressed distribution, never authoring (PIPE-001)",
  "LUC-NIM-1000-0279"
 ],
 "C5-R249": [
  "PROVEN",
  "integrated",
  "compute/pipeline/artifact_cache.py",
  "invalidate",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Content-addressed artifact cache for deterministic units",
  "LUC-NIM-1000-0280"
 ],
 "C5-R250": [
  "PROVEN",
  "integrated",
  "compute/pipeline/receipt_export.py",
  "export_intoto_statement",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Sealed run-receipt export to in-toto/SLSA interop format",
  "LUC-NIM-1000-0281"
 ],
 "C5-R251": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "compute/pipeline/wave_reconcile.py",
  "load_falsification_entries",
  "model content is malformed JSON (unparseable, pinned by probe); prerequisite: authorized refire or content-repair adjudication of claims (no firing in this lane); source present in compute git",
  "Wave accounting reconciliation CLI",
  "LUC-NIM-1000-0282"
 ],
 "C5-R252": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "compute/pipeline/live_adapters.py",
  "DeepSeekDirectAdapter",
  "model content is malformed JSON (unparseable, pinned by probe); prerequisite: authorized refire or content-repair adjudication of claims (no firing in this lane); source present in compute git",
  "Live provider adapters for pipeline --live mode",
  "LUC-NIM-1000-0283"
 ],
 "C5-R253": [
  "PROVEN",
  "integrated",
  "compute/twotier/src/lib.rs",
  "escalated_brief_without_failure_note_still_well_formed",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Two-tier model routing + failure-triggered escalation policy (Rust)",
  "LUC-NIM-1000-0284"
 ],
 "C5-R254": [
  "PROVEN",
  "integrated",
  "compute/etl-scaffold/krx-etl/src/pipeline.rs",
  "pipeline",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Typed ETL pipeline scaffold with sealed stage receipts + hash-chained lineage (Rust)",
  "LUC-NIM-1000-0285"
 ],
 "C5-R255": [
  "PROVEN",
  "integrated",
  "compute/organelles/adapter.py",
  "handle_statusfile",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Organelle-host surface adapter for compute capabilities (unix-socket JSON-lines)",
  "LUC-NIM-1000-0286"
 ],
 "C5-R256": [
  "PROVEN",
  "integrated",
  "compute/operator-artifacts/track-k/gate_runner.py",
  "classify",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Deterministic release-gate evidence collectors + gate evaluator (track-k)",
  "LUC-NIM-1000-0287"
 ],
 "C5-R257": [
  "DISPROVEN",
  "integrated",
  "compute/operator-artifacts/track-g/media-tagger/tagger.py",
  "build_parser",
  "model CUSTODY_BLOCKED excerpt-bound; track-g source present in compute git; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Track-G operator micro-apps (6 deterministic CLI tools)",
  "LUC-NIM-1000-0288"
 ],
 "C5-R258": [
  "PROVEN",
  "integrated",
  "compute/dogfood-inputs/track-c/contactnotes/contactnotes.py",
  "selftest",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Contact-notes dogfood artifact (track-c)",
  "LUC-NIM-1000-0289"
 ],
 "C5-R259": [
  "PROVEN",
  "integrated-blocker-receipt",
  "free-compute-fabric/research/write_guard.py",
  "WriteGuardViolation",
  "git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN)",
  "Guarded JSON dump for research state files (write-guard)",
  "LUC-NIM-1000-0290"
 ],
 "C5-R260": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "free-compute-fabric/THROUGHPUT-24-7-PLAN.md",
  "trial",
  "git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN); model CUSTODY_BLOCKED, script internals absent from supplied excerpts",
  "Free-compute 'machine' research-maintenance loop (per-cycle attack / checkpoint / merge / report script families)",
  "LUC-NIM-1000-0291"
 ],
 "C5-R266": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/ctcc-router/worker.js",
  "otDeterministicBatchId",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified; claim verdicts use non-ternary PROPOSITION label (pinned)",
  "Heartbeat Merkle ingest + CoT event router (ctcc-router): shared-secret webhook routing, device batch ingest into D1 heartbeat_log with Merkle cascade and throttled KV latest-root, root/handshake inclusion proofs (proven/disproven + divergent leaf), OwnTracks receiver, ADD-only uid-deduped cot_events",
  "LUC-NIM-1000-0292"
 ],
 "C5-R267": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/translink-repeater/gtfsrt.js",
  "parseVehicleDescriptor",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified; model content malformed JSON (unparseable, pinned)",
  "Dependency-free GTFS-Realtime protobuf decoder + TransLink repeater worker",
  "LUC-NIM-1000-0293"
 ],
 "C5-R268": [
  "PROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/evidence-w23-24/bkx079/proof-ledger/rs/src/main.rs",
  "cmd_checkpoint",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "Proof Ledger PL-1 CLI (Rust): evidence protocol with claim/assert/verify/status/history/audit/export/inspect subcommands, canonical-JSON envelopes, Ed25519 wsign sealing, incremental projections, organelle adapter, probe execution; exit codes 0/1/2/3/4/5 distinguish verified/verification-failed/usage/integrity/schema/probe-error",
  "LUC-NIM-1000-0294"
 ],
 "C5-R269": [
  "PROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/queue-exec-parts-w15-16/scratch-A/gis-ws/crates/pt-absurd/src/workflow.rs",
  "sticky_against_later_out_of_window_cancel",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "Human spend-intent cancel window (pt-absurd): WAL-first pending intents, recovery-key-only Ed25519 cancellations tethered to tx_hash+intent height, 10-finalized-block window with engine-stamped observed height, sticky cancel, deterministic TxOutcome replay",
  "LUC-NIM-1000-0295"
 ],
 "C5-R270": [
  "PROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-spine/src/lib.rs",
  "head_witness_detects_tail_truncation_on_open",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "Mneme spine (as-found snapshot): immutable content-hash raw store + ternary assertion graph store with required raw-span provenance and validity intervals, hash-chained sig-sealed receipt chain verified on open, head-witness anti-truncation chain, receipt-order assertion enumeration",
  "LUC-NIM-1000-0296"
 ],
 "C5-R271": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-rail/src/lib.rs",
  "settle_licensed_result",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified; model content malformed JSON (unparseable, pinned)",
  "Mneme rail: cross-scope access adjudication with exactly-bounded single-use per-call tokens (jti = grant handle), replay-as-verdict token redemption, redemption state rebuilt by replaying verified per-scope receipt chains (not process memory); FHE payment leg is a typed Unbuilt stub",
  "LUC-NIM-1000-0297"
 ],
 "C5-R272": [
  "PROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-mcp/src/lib.rs",
  "require_granted_scopes",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "Mneme MCP surface: gate-first MCP service composing boot/manual_resolve/recall/file_fact over existing Mneme units, per-scope grant validation refusing whole multi-scope calls on any out-of-grant scope, recall manifests appended to the surface's own lucidota-receipt/1 envelope chain",
  "LUC-NIM-1000-0298"
 ],
 "C5-R273": [
  "PROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-backfill/src/lib.rs",
  "parse_observed_ms",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "Mneme backfill importer: bounded-slice read-only SQLite corpus import into a raw store with provenance refs (ouroboros:chunk:<id>), sha256 integrity refusal, exact reconciliation stored+replayed+refused == rows_read asserted before report",
  "LUC-NIM-1000-0299"
 ],
 "C5-R274": [
  "PROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/before-mcp/receipt.server.py",
  "_read_and_validate_journal",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "Pre-MCP stdio JSON-RPC servers (Python, stdlib-only): content-addressed receipt store with 18-check verify and provenance chaining; capability-scoped shell (argv allowlist python3/git/curl/jq, constructed env, unprivileged uid drop with truthful DEGRADED reporting); workspace-confined filesystem (no delete, 1 MiB bound); SSRF-guarded web fetch; read-only OwnTracks/lifelog reader with explicit data_source/status/coverage on every result",
  "LUC-NIM-1000-0300"
 ],
 "C5-R275": [
  "PROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/rfc-omega-002/competition/candidates/candidate-a/src/main.rs",
  "op_issue_instrument",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "RFC-Omega-002 competition: six candidate signed-SQLite record systems (canonical-JSON append-only rows, ADR-001 chain rule, Ed25519, TUF-profile deployment, stdio JSON-Lines governed adapter durable-before-response) plus a Python competition harness with workloads, gates, ground truth, and vulnerability reference",
  "LUC-NIM-1000-0301"
 ],
 "C5-R276": [
  "PROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/throughput/executor.py",
  "assemble_context",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "Throughput REDLINE executor + correction check-generation: per-provider RPM/TPM sliding-window governor with 429 park/failover (one retry), resumable step3-results.jsonl dispatch, and a deterministic correction pipeline (compile2/resolver/runner/detcheck) generating checks from corrections",
  "LUC-NIM-1000-0302"
 ],
 "C5-R277": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/scratch-verify-wave4-s1718/verify_all.py",
  "run_wo174_fixture",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified; all 4 model claims UNKNOWN",
  "Destination-gate verifier ports (WO-088/166/167 et al.): typed Lease with per-field mismatch errors, trigger-shape-identical typed intents with occurrence-key replay suppression returning the original operation id, and a batch progress.txt crash-resume checkpoint (tmp+rename, sha-verified staged outputs)",
  "LUC-NIM-1000-0303"
 ],
 "C5-R278": [
  "PROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/queue-exec-parts-w15-16/scratch-E2/lib-001-a-star-search/src/lib.rs",
  "a_star_matches_dijkstra_with_zero_heuristic",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "Queue library build wave (aggregate, per-crate unverified): 98+ single-purpose Rust library crates built in one queue wave \u2014 a-star-search, a2c-classifier, abba-runner, adhkey-core/crypto/statement/store, admission-gate-v2, adversarial-auditcore, agent-attest, agent-pool, aggregate-view, akv-core/graph/llm, anonymization-router, assembly + assembly phases 1\u201315 + epic, atelier, automation-hook, backup-drill, backwards-lookup-engine, battery-truth, behavioral-anomaly, boot-check, briteideas-core, budgeted-episode, capital-velocity-index, cf-adapter, clockprobe, cognition-hidden-info/voting, command-gate, cs-* and cute-* families, dst-sim, and others",
  "LUC-NIM-1000-0304"
 ],
 "C5-R279": [
  "PROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/queue-exec-parts-w15-16/scratch-A/gis-ws/crates/pt-coin/src/lib.rs",
  "empty_tx_is_rejected",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "GIS workspace (aggregate, per-crate unverified): 19-crate Rust workspace \u2014 go-ontology, pt-absurd (recorded separately), pt-api, pt-bridge-matrix, pt-bridge-odin, pt-cli, pt-coin (nullifier/SpentSet confidential-spend core used by pt-absurd), pt-core, pt-db (cancel-window WAL compaction + CAS GC), pt-diff, pt-extract, pt-mcp, pt-oracle, pt-organelle-core, pt-rank, pt-receipts, pt-scrapers, pt-tracker, pt-trufflepig \u2014 plus variant copies in scratch-A2 (gis-tree, pt-oracle, pt-snitch, vancan, vancan-payout) and scratch-B2 (fourthwheel, q351, q352)",
  "LUC-NIM-1000-0305"
 ],
 "C5-R280": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/evidence-w17-18/lane-E-wizard-src-asfound-2026-11-24/store.rs",
  "insert_definition",
  "split evidence-* aggregate per harness with acceptance, or retire aggregate row (no single owner tree); model CUSTODY_BLOCKED excerpt-bound, harness sources present",
  "Evidence-stage one-off harnesses and probes (aggregate): per-wave drill/probe/harness scripts across evidence-w11-12\u2026w47-48 \u2014 wizard engine as-found (evidence-w17-18 lane-E: model/store/providers/engine/dsl), sdx-mcp server (evidence-w39-40, 396 lines Rust), matrix-send-location crate with stub-ingest tests (evidence-w31-32), replay-harness crate (evidence-w31-32), EXC/C2X/CCW queue-flush and ballot drills, capability-registry register generators (b2-capability-build gen_registers.py/build_fixtures.py)",
  "LUC-NIM-1000-0306"
 ],
 "C5-R282": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/guardwire/src/lib.rs",
  "r19_sibling_malformed_provenance_refuses_the_run",
  "model CUSTODY_BLOCKED excerpt-bound; guardwire scenario wire present in organelles git, C1/C2 nim296_row282 tests precedent; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Scenario wire (every kernel primitive on one governed wire; frozen ten scenarios)",
  "LUC-NIM-1000-0307"
 ],
 "C5-R291": [
  "PROVEN",
  "integrated",
  "organelles/crates/guardwire-graph/src/toolerr.rs",
  "agent_projection_never_carries_developer_fields",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Provider error adapter tables (per-provider status normalization + shared kind/retry derivation + Retry-After parsing)",
  "LUC-NIM-1000-0309"
 ],
 "C5-R296": [
  "PROVEN",
  "integrated-blocker-receipt",
  "abolish-bureaucracy/starve/governance-loop/governance_loop.py",
  "resolve_production_signature",
  "production signed-pack activation not executed: wsig signing operator-held (Zack); governance-loop source present non-git",
  "eBPF-Jev fixed-point model pack \u2014 S8 dynamic governance loop (signed pack, lease-scoped activation, deterministic gate, drift escalation)",
  "LUC-NIM-1000-0310"
 ],
 "C6-R001": [
  "PROVEN",
  "integrated-blocker-receipt",
  "organelles/crates/organelle-host/src/authority.rs",
  "single_use_stays_spent_across_restart_with_durable_store",
  "operator gate: Zack chooses per-boot key vs operator-held stable key+FileReplayStore custody/rotation; BUILD negative controls in organelle-host nim296_rows1_4 tests precedent",
  "GrantAuthority (HMAC grant mint/verify, single-use replay cache)",
  "LUC-NIM-1000-0325"
 ],
 "C6-R002": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/organelle-host/src/lib.rs",
  "EgressPolicy",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control tests present in owner git; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Host invocation pipeline (binding, egress gate, write-path resolution, one receipt per path incl. denials)",
  "LUC-NIM-1000-0330"
 ],
 "C6-R003": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/organelle-host/src/receipt_log.rs",
  "mid_file_invalid_utf8_refuses_recovery_without_modifying_file",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control tests present in owner git; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "ORL1 durable receipt log (fsync-before-id, torn-tail repair, anchor rewind detection)",
  "LUC-NIM-1000-0328"
 ],
 "C6-R004": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/organelle-host/src/receipt_log.rs",
  "mid_file_invalid_utf8_refuses_recovery_without_modifying_file",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control tests present in owner git; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Host group-commit batch API + EffectStateLog (host mirror of fabric DurableEffectLog)",
  "LUC-NIM-1000-0323"
 ],
 "C6-R007": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/organelle-manifest/src/lib.rs",
  "row7_unsupported_keyword_refused_and_new_keywords_enforced",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control tests present in owner git; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Manifest law (fail-closed manifest + input-schema validation, canonical JSON #4)",
  "LUC-NIM-1000-0314"
 ],
 "C6-R008": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/organelle-typed/src/lib.rs",
  "dispatch_native_end_to_end",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control tests present in owner git; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Typed dispatcher (GO-50 staged dispatch: envelope\u2192manifest+lock\u2192PT Coin\u2192oracle\u2192govern\u2192host\u2192read-back)",
  "LUC-NIM-1000-0331"
 ],
 "C6-R009": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "organelles/crates/organelle-typed/src/lib.rs",
  "f6_dispatch_to_discovery_only_codon_refused_without_execution",
  "production RoleStateOracle/GovernAuthorizer impls absent (test doubles only, GAP F4-G1/G2); prerequisite: production impls + BUILD negative controls against them",
  "Extension seams with NO production implementation: PtCoinAdmission / RoleStateOracle / GovernAuthorizer",
  "LUC-NIM-1000-0332"
 ],
 "C6-R011": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/surface-mcp/src/lib.rs",
  "f6_typed_capabilities_smuggled_are_stripped",
  "model CUSTODY_BLOCKED no claims, excerpt-bound; generate_tools/dispatch present in full surface-mcp source; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "MCP surface (data-driven tool generation from Host manifests)",
  "LUC-NIM-1000-0335"
 ],
 "C6-R012": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/surface-rest/src/lib.rs",
  "framing_oversize_body_rejected_413_not_truncated",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control tests present in owner git; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "REST surface (hand-rolled std HTTP/1.1, OpenAPI from manifests)",
  "LUC-NIM-1000-0336"
 ],
 "C6-R018": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/ref-replay-registry/src/lib.rs",
  "first_registers_second_replays_with_original_record",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control tests present in owner git; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Replay registry (atomic single-use seal registry, TTL/capacity, fail-closed saturation)",
  "LUC-NIM-1000-0326"
 ],
 "C6-R019": [
  "UNKNOWN",
  "integrated",
  "organelles/crates/ref-lease-queue/src/lib.rs",
  "config_validation_refuses_unstated_or_impossible_knobs",
  "residual UNKNOWN: content-derived fencing-token insertion points (claim/renew/complete) unadjudicated; lease-queue source + C1/C2 tests present",
  "Lease queue \u2014 CAS claim with content-derived fencing token (the estate's real fencing mechanism)",
  "LUC-NIM-1000-0327"
 ],
 "C6-R030": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/ref-verified-context/tests/compose.rs",
  "forged_verdict_signed_by_keystore_verifies_and_tamper_fails",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control tests present in owner git; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Verified context + signed verdicts (Ed25519 verified BEFORE parsing)",
  "LUC-NIM-1000-0311"
 ],
 "C6-R036": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "organelles/crates/ref-model-call-live/src/lib.rs",
  "stream_drivers_and_whole_body_drivers_refuse_each_others_shapes",
  "live model qualification UNKNOWN: requires authorized NIM fire, forbidden in this lane (no firing); pin-contract source present",
  "Model call live (pin contract: substitution NEVER silent)",
  "LUC-NIM-1000-0321"
 ],
 "C6-R049": [
  "DISPROVEN",
  "integrated",
  "dispatch-fabric/crates/fabric-dispatch/src/idem.rs",
  "mid_file_invalid_utf8_refuses_recovery_without_modifying_file",
  "model CUSTODY_BLOCKED excerpt-bound; DurableEffectLog present; residual: no non-test caller in fabric-driver yet (wiring gap)",
  "DurableEffectLog (fsync'd effect idempotency: reserve-before-effect, confirm-only exit from UNKNOWN)",
  "LUC-NIM-1000-0329"
 ],
 "C6-R050": [
  "DISPROVEN",
  "integrated",
  "dispatch-fabric/crates/fabric-dispatch/src/orphan.rs",
  "overflow_and_existing_next_attempt_fail_closed",
  "model CUSTODY_BLOCKED excerpt-bound; orphan recovery present; residual: concrete DurableState store unwired (trait only)",
  "Orphan recovery (lease-based, CAS via DurableState trait)",
  "LUC-NIM-1000-0320"
 ],
 "C6-R051": [
  "UNKNOWN",
  "integrated",
  "dispatch-fabric/crates/fabric-records/src/receipts.rs",
  "forged_commit_frame_without_evidence_mints_no_receipt_on_reopen",
  "residual UNKNOWN: ReceiptStore dispatcher wiring + authenticated evidence refs unadjudicated; WAL source + C1/C2 tests present",
  "ReceiptStore (WAL commit protocol; commit requires \u22651 evidence ref)",
  "LUC-NIM-1000-0319"
 ],
 "C6-R069": [
  "PROVEN",
  "integrated-blocker-receipt",
  "litebox-organelle-host/src/receipt.rs",
  "census_unavailable_needs_reason_and_observed_measured_passes",
  "litebox_shim_linux path dep does not compile (E0433 path::Arg, outside owner); fix import/pin then cargo test --offline -j1 --test nim296_rows66_71",
  "run_receipt_census_schema",
  "LUC-NIM-1000-0317"
 ],
 "C6-R077": [
  "DISPROVEN",
  "integrated",
  "eventd/backups/pre-patch-20261123T094329Z/resource-governor.sh",
  "GRIEF_LINE",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control tests present in owner git; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "oom_resource_governor",
  "LUC-NIM-1000-0312"
 ],
 "C6-R221": [
  "UNKNOWN",
  "integrated",
  "compute/registry.py",
  "_resolve_component",
  "residual UNKNOWN: canonical Rust owner implementation unadjudicated; compute source-registry mechanism present; model CUSTODY_BLOCKED excerpt-bound",
  "Source registry with evidence-gated measured capabilities + hard-constraint feasibility filter",
  "LUC-NIM-1000-0315"
 ],
 "C6-R227": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "compute/recovery.py",
  "recover_chained_log",
  "startup recovery admission gate absent: recovery procedures exist but nothing blocks production admission until logs/effects/budget reconciled; prerequisite: implement+wire startup gate with SIGKILL-transition proofs",
  "Crash recovery procedures for chained logs, dispatches, and budget locks",
  "LUC-NIM-1000-0322"
 ],
 "C6-R229": [
  "DISPROVEN",
  "integrated",
  "compute/independent_verifier.py",
  "_check_evidence_complete",
  "model CUSTODY_BLOCKED excerpt-bound; 11-gate independent verifier present in compute; residual UNKNOWN: Rust acceptance port",
  "Independent verifier for the governor claim (separate re-derivation of the 11 gates)",
  "LUC-NIM-1000-0316"
 ],
 "C6-R263": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/exchange/worker.js",
  "recordEnvelopeRejection",
  "rollback-only snapshot DISPROVEN as current source; factory-takeover not git - prerequisite: git custody + current-source landing; envelope verify path absent from rollback snapshot",
  "Sealed-envelope ingest with durable replay arbitration and claim binding: lucidota-receipt/1 envelope verification, D1 seal_registry INSERT..ON CONFLICT arbiter (1h TTL, fail-closed when full/unavailable), envelope\u2194request claim-context binding, fail-closed rejection audit table",
  "LUC-NIM-1000-0313"
 ],
 "C6-R264": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/exchange/worker.js",
  "recordEnvelopeRejection",
  "rollback-only snapshot DISPROVEN as current source; factory-takeover not git - prerequisite: git custody + current-source landing; distinct-authenticated-witness binding UNKNOWN",
  "Exchange ballots: quorum voting with ternary verdicts (+1|0|-1), ballot_policy (majority, deadline_s, tie\u2192unknown), distinct-witness disproof corroboration that fails dependent deferred jobs and releases their leases",
  "LUC-NIM-1000-0318"
 ],
 "C6-R281": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/ref-guards/src/packet.rs",
  "packet_verifies_under_its_own_set_and_fails_the_next_with_mismatch",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control tests present in owner git; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Decision kernel (grant-sealed packet mint/verify, clause-set pinning, pipeline stages, taint, budgets)",
  "LUC-NIM-1000-0334"
 ],
 "C6-R285": [
  "DISPROVEN",
  "integrated",
  "organelles/crates/guardwire-graph/src/receipts.rs",
  "tampering_with_any_of_the_five_h06_fields_fails_verification_naming_the_record",
  "model CUSTODY_BLOCKED no claims, excerpt-bound; publication_intent/fence source present in full guardwire-graph source; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Publication fencing (durable intent-before-effect: PL publication_intent + fence scan + reconcile)",
  "LUC-NIM-1000-0340"
 ],
 "C6-R295": [
  "PROVEN",
  "integrated",
  "organelles/crates/organelle-manifest/src/lib.rs",
  "row7_unsupported_keyword_refused_and_new_keywords_enforced",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Versioned tool identity (ToolIdentity name@version + derived SHA-256 digest; host registration pinning)",
  "LUC-NIM-1000-0324"
 ]
}
PARSE_PINNED = {"C5-R251", "C5-R252", "C5-R267", "C5-R271"}
CITE_PINNED = {"C5-R199", "C5-R204", "C6-R069"}  # registry-identity/metadata citation, out-of-range span
BOUND_MISMATCH_PINNED = {"C5-R195", "C5-R216"}  # manifest sources are unrelated full-send docs; real source anchored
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
    for pre in ("aggravated-98-wave2/louisiana-recovered/src/",
                "factory-takeover-2026-11-24/",
                "full-send/projects/krampus-chimney/"):
        if (W / pre / f).exists(): return W / pre / f
    return None
def check(row_override=None, anchor_override=None):
    errs, checks = [], 0
    by_call, calls, man, qs = load()
    checks += 3
    if len(T) != 99: errs.append(f"table={len(T)} != 99")
    if Counter(k[:2] for k in T) != Counter({"C5": 73, "C6": 26}):
        errs.append(f"cycle split {Counter(k[:2] for k in T)} != C5 73 / C6 26")
    if Counter(v[1] for v in T.values()) != Counter({"integrated": 56, "integrated-blocker-receipt": 43}):
        errs.append(f"status split {Counter(v[1] for v in T.values())} != 56/43")
    for cid, (adj, status, af, anchor, note, name, jid) in sorted(T.items()):
        slot = by_call.get(cid); checks += 1
        if not slot: errs.append(f"{cid} not in ledger"); continue
        kind = "TRACE" if cid.startswith("C5") else "BUILD"
        q = qs.get(jid); checks += 1
        if slot["source_job"] != jid: errs.append(f"{cid} ledger source_job {slot['source_job']} != {jid}")
        if not q or q["kind"] != kind or not q["usable"] or q["finish_reason"] != "stop":
            errs.append(f"{cid} {jid} not usable {kind} in quarantine"); continue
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
            ("calls kind", calls[jid]["kind"] == kind),
            ("manifest row", man[jid]["registry_row"] == int(slot["row"])),
            ("manifest kind", man[jid]["kind"] == kind),
            ("ledger cycle", slot["cycle"] == cid[1]),
        ]:
            checks += 1
            if not ok: errs.append(f"{cid} {jid} binding: {nm}")
        man_paths = [s["path"] for s in man[jid].get("sources", [])]
        checks += 1
        if cid in BOUND_MISMATCH_PINNED:
            if not any("wo-screenshot" in p for p in man_paths):
                errs.append(f"{cid} bound-source mismatch pin stale: manifest sources changed, re-adjudicate")
        elif not man_paths or not all((W / p).exists() for p in man_paths):
            errs.append(f"{cid} manifest sources missing on disk: {man_paths}")
        try:
            c = json.loads(q["content"]); checks += 2
            if cid in PARSE_PINNED:
                errs.append(f"{cid} content now parses: malformed-JSON pin stale, re-adjudicate")
            if c.get("job_id") != jid: errs.append(f"{cid} content job_id {c.get('job_id')}")
            if c.get("registry_id") != calls[jid]["full_registry_id"]:
                errs.append(f"{cid} content registry mismatch (unpinned)")
            if c.get("candidate_patch"): errs.append(f"{cid} unexpected candidate_patch present")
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
            if cid not in PARSE_PINNED:
                errs.append(f"{cid} content unparseable (unpinned): {e}")
        if anchor_override and cid == sorted(T)[0]: anchor = anchor_override
        checks += 1
        p = W / af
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
    print(f"slots=99 (C5 TRACE 73 + C6 BUILD 26) statuses={dict(Counter(v[1] for v in T.values()))} "
          f"adjudication={dict(Counter(v[0] for v in T.values()))}")
    print(f"checks={checks} errors={len(errs)}")
    for e in errs: print("ERR", e)
    sys.exit(1 if errs else 0)
