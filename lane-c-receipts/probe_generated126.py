#!/usr/bin/env python3
"""Generated new usable 126 integration probe (C3 55 + C4/C5/C6 27 + C7 44).
No firing. Rechecked 2026-12-25: chunk 12:00:45Z-12:45:45Z new 126/126
usable/stop; quarantine 270 = 268 ok + 2 error
(GEN-C3-R201/R207, still queued/refire); generated index/prompts 325 =
270 attempts + 55 not fired; prior generated
integrated/blocker 142/325. At dispatch this batch:
{'queued-generated': 96, 'queued-generated-custody': 30}; linkage {'PATH-RESOLVED': 78, 'PATH-PARTIAL': 5, 'PATH-UNRESOLVED': 10, 'EXTERNAL-NO-LOCAL-SOURCE': 13, 'TOKEN-DIR': 4, 'CUSTODY-MISSING': 3, 'PROVIDER-MODEL': 10, 'CONNECTOR': 3}; source_path resolved
62/126. Binding per slot: ledger source_job/row/cycle/
angle/owner, generated index+prompts id/cycle/row/angle/source_path/sha256,
prompt sha256 recomputed == quarantine prompt_sha256, usable/stop/model,
content_chars == len(content), prompt Row name/owner/linkage vs T/ledger.
Model verdicts: 104 explicit UNKNOWN + 22 no explicit
verdict token (UNKNOWN in content, pinned); no final PROVEN/DISPROVEN.
Adjudication: 126 UNKNOWN/integrated-blocker-receipt; angle mechanism not
established in bound source, same-row anchor presence != consumer/E2E/
acceptance proof; blocker = prefilled custody/operator-gate, else inherited
exact same-row blocker base (slot-specific malformed tails excluded), else
angle prerequisite, plus angle suffix. Text-only is not done: this probe +
receipts + commit are the artifact; blocker-receipt is not angle closure.
Usage: probe_generated126.py [--self-test]
"""
import csv, hashlib, json, re, sys
from collections import Counter
from pathlib import Path
W = Path.home() / "workspace"
BASE = W / "nim-2000-2026-12-24"
PLACEHOLDER = "(no resolved local source; custody/context only \u2014 do not invent file contents)"
# call_id -> [adjudication,status,anchor_file,anchor,blocker,name,job,linkage,explicit,source_path,cycle,angle]
T = {'C3-R208': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-throttle/muse-run/extract.py',
             'static_label_text',
             'git custody landing of non-git owner source + per-row acceptance suite + wired consumer '
             '(source present, acceptance UNKNOWN); wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite '
             'land wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'muse-run experiment pipeline: conversation-context extraction, static/selection/delta event '
             'labelling, embedding + LLM prediction, sealed-label scoring, prospective trial',
             'GEN-C3-R208',
             'PATH-RESOLVED',
             True,
             'full-throttle/muse-run/extract.py',
             3,
             'wire-consumer'],
 'C3-R209': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-throttle/hypertimeline/backfill-2026-11-28/backfill_run.py',
             'sources_fingerprint',
             'git custody landing of non-git owner source + per-row acceptance suite + wired consumer '
             '(source present, acceptance UNKNOWN); wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite '
             'land wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'hypertimeline backfill/merge tooling (2026-11-28): projection build/diff, dedup by chunk hash, '
             'provenance closure recompute',
             'GEN-C3-R209',
             'PATH-RESOLVED',
             True,
             'full-throttle/hypertimeline/slot3b_dryrun.py',
             3,
             'wire-consumer'],
 'C3-R210': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-throttle/retrieval-causal-work/benchmark.py',
             'hybrid_rank',
             'git custody landing of non-git owner source + per-row acceptance suite + wired consumer '
             '(source present, acceptance UNKNOWN); wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite '
             'land wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'retrieval-causal-work: retrieval arm comparison (FTS vs cosine vs graph-rank vs hybrid) + '
             'causal screen',
             'GEN-C3-R210',
             'PATH-RESOLVED',
             True,
             'full-throttle/retrieval-causal-work/benchmark.py',
             3,
             'wire-consumer'],
 'C3-R211': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-throttle/not-chaos-data/pipeline.py',
             'tails_and_stats',
             'git custody landing of non-git owner source + per-row acceptance suite + wired consumer '
             '(source present, acceptance UNKNOWN); wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite '
             'land wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'not-chaos pipeline: graph descendant/chaos statistics with matched null models (nullA/nullB) '
             'and synthetic-history generator',
             'GEN-C3-R211',
             'PATH-RESOLVED',
             True,
             'full-throttle/not-chaos-data/pipeline.py',
             3,
             'wire-consumer'],
 'C3-R212': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-throttle/ledger-repair/swap.py',
             'repair',
             'git custody landing of non-git owner source + per-row acceptance suite + wired consumer '
             '(source present, acceptance UNKNOWN); wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite '
             'land wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'ledger-repair: ledger torn-append/interleave healing with concurrency tests',
             'GEN-C3-R212',
             'PATH-RESOLVED',
             True,
             'full-throttle/ledger-repair/swap.py',
             3,
             'wire-consumer'],
 'C3-R213': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-throttle/attack-battery-2/scripts/fractal_analysis.py',
             'load_counts',
             'git custody landing of non-git owner source + per-row acceptance suite + wired consumer '
             '(source present, acceptance UNKNOWN); wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite '
             'land wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'attack-battery-2: synthetic-history attack corpus generation + doctrine/paste feature '
             'classifiers (centroid, Vuong test)',
             'GEN-C3-R213',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             3,
             'wire-consumer'],
 'C3-R214': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-send/brief-lint.sh',
             'dispatch',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer',
             'brief-lint: lane-brief linter enforcing forbidden git ops / brief structure (shell)',
             'GEN-C3-R214',
             'PATH-RESOLVED',
             True,
             'full-send/brief-lint.sh',
             3,
             'wire-consumer'],
 'C3-R215': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-send/wo-200/wo-batch-fixtures/src/bin/wo105.rs',
             'relationship',
             'per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != '
             'verified; wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl '
             'denials not established in bound source (no firing); prerequisite land wiring patch or '
             'reachability test proving consumer, or exact blocker above clears first',
             'wo-200 fixture/audit binary fleet: ~90 single-WO Rust binaries (validators, archive '
             'enumerators, hash tools, register imports, scheduler prototype)',
             'GEN-C3-R215',
             'PATH-PARTIAL',
             True,
             'full-send/wo-200/hash-tool/src/main.rs',
             3,
             'wire-consumer'],
 'C3-R216': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-send/wo-screenshot/README.md',
             'WO-SCREENSHOT — Perception-verification two-step for screenshot lanes',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer',
             'krx-scheduler (BONUS ground): in-memory scraper interval scheduler with success/failure state '
             '+ JSON round-trip',
             'GEN-C3-R216',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             3,
             'wire-consumer'],
 'C3-R217': ['UNKNOWN',
             'integrated-blocker-receipt',
             'polymath-factory/diff-pagerank/src/lib.rs',
             'dangling_count',
             'true P217=Row162 Indy polycareer, no bound source; seed permutation corrected, adjudicated '
             'TRUE row; exact prerequisite: recover donor model/schema/manifest + provenance then bind '
             'policy/selection contracts; canonical round2 C1-R217 still firing-lane; wire-consumer UNKNOWN: '
             'reachable production consumer + per-invocation receipt incl denials not established in bound '
             'source (no firing); prerequisite land wiring patch or reachability test proving consumer, or '
             'exact blocker above clears first',
             'diff-pagerank / sheaf-h1 / knife-tracker-recovery / go50-redteam / bench-smoke (polymath small '
             'experiments): differential pagerank, sheaf H1 protocol implementation, knife-tracker recovery '
             'code, GO-50 redteam probes, graphapp bench smoke',
             'GEN-C3-R217',
             'PATH-RESOLVED',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)',
             3,
             'wire-consumer'],
 'C3-R235': ['UNKNOWN',
             'integrated-blocker-receipt',
             'compute/burn.py',
             '_pipeline_dryrun_governor',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer',
             'Burn engine (sustained parallel dispatch supervisor under measured ceilings)',
             'GEN-C3-R235',
             'PATH-RESOLVED',
             True,
             'compute/burn.py',
             3,
             'wire-consumer'],
 'C3-R236': ['UNKNOWN',
             'integrated-blocker-receipt',
             'compute/pipeline/flags.py',
             'DEPRECATED (2026-10-10, rust-audit converter B): ported to Rust at',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer',
             'Pipeline feature flags + global kill switch',
             'GEN-C3-R236',
             'PATH-RESOLVED',
             True,
             'compute/pipeline/flags.py',
             3,
             'wire-consumer'],
 'C3-R237': ['UNKNOWN',
             'integrated-blocker-receipt',
             'compute/pipeline/allocate.py',
             '_sweep_expired_locked',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer',
             'Tiered quota allocator with TTL reservations, idempotency, fairness caps, kill-and-replay log',
             'GEN-C3-R237',
             'PATH-RESOLVED',
             True,
             'compute/pipeline/allocate.py',
             3,
             'wire-consumer'],
 'C3-R238': ['UNKNOWN',
             'integrated-blocker-receipt',
             'compute/pipeline/workorder.py',
             '_validate_typed_work_order',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer',
             'Work-order structural parser (plain text -> lucidota-sched/1#typed-work-order)',
             'GEN-C3-R238',
             'PATH-RESOLVED',
             True,
             'compute/pipeline/workorder.py',
             3,
             'wire-consumer'],
 'C3-R239': ['UNKNOWN',
             'integrated-blocker-receipt',
             'compute/pipeline/partition.py',
             '_pinned_default_prompt_ref',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer',
             'Deterministic partition/group of goals into T3 units and T2 bundles',
             'GEN-C3-R239',
             'PATH-RESOLVED',
             True,
             'compute/pipeline/partition.py',
             3,
             'wire-consumer'],
 'C3-R240': ['UNKNOWN',
             'integrated-blocker-receipt',
             'compute/pipeline/worker.py',
             'sanitize_or_reject',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer',
             'Worker runtime: tier envelopes + supervised single-unit execution with sealed attempt receipts',
             'GEN-C3-R240',
             'PATH-RESOLVED',
             True,
             'compute/pipeline/worker.py',
             3,
             'wire-consumer'],
 'C3-R241': ['UNKNOWN',
             'integrated-blocker-receipt',
             'compute/pipeline/driver.py',
             '_t3_sentence_fold_is_instruction',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer',
             'Pipeline driver CLI (dry-run / shadow / live batch-compile pipeline)',
             'GEN-C3-R241',
             'PATH-RESOLVED',
             True,
             'compute/pipeline/driver.py',
             3,
             'wire-consumer'],
 'C3-R242': ['UNKNOWN',
             'integrated-blocker-receipt',
             'compute/pipeline/checks.py',
             '_oracle_fail',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer',
             'Deterministic tier check ops (PIPE-007)',
             'GEN-C3-R242',
             'PATH-RESOLVED',
             True,
             'compute/pipeline/checks.py',
             3,
             'wire-consumer'],
 'C3-R243': ['UNKNOWN',
             'integrated-blocker-receipt',
             'compute/pipeline/retry.py',
             'read_dead_letters',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer',
             'Fixed per-class retry policy + dead-letter',
             'GEN-C3-R243',
             'PATH-RESOLVED',
             True,
             'compute/pipeline/retry.py',
             3,
             'wire-consumer'],
 'C3-R244': ['UNKNOWN',
             'integrated-blocker-receipt',
             'compute/pipeline/shadow.py',
             '_refuse_nonregular_path',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer',
             'Shadow plan builder + divergence comparator (PIPE-010)',
             'GEN-C3-R244',
             'PATH-RESOLVED',
             True,
             'compute/pipeline/shadow.py',
             3,
             'wire-consumer'],
 'C3-R245': ['UNKNOWN',
             'integrated-blocker-receipt',
             'compute/pipeline/dispatch.py',
             'verify_gate_receipts',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer',
             'Enforced canary dispatch gate with kill drill + reconcile (PIPE-011)',
             'GEN-C3-R245',
             'PATH-RESOLVED',
             True,
             'compute/pipeline/dispatch.py',
             3,
             'wire-consumer'],
 'C3-R246': ['UNKNOWN',
             'integrated-blocker-receipt',
             'compute/pipeline/falsification.py',
             '_canonical_production_log',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer',
             'Tamper-evident falsification log with witness pin + proof-ledger anchor (pipeline module)',
             'GEN-C3-R246',
             'PATH-RESOLVED',
             True,
             'compute/pipeline/falsification.py',
             3,
             'wire-consumer'],
 'C3-R247': ['UNKNOWN',
             'integrated-blocker-receipt',
             'compute/pipeline/code_snapshot.py',
             '_snapshot_import_time_digests',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer',
             'Import-time code-identity snapshot + live-module drift audit',
             'GEN-C3-R247',
             'PATH-RESOLVED',
             True,
             'compute/pipeline/code_snapshot.py',
             3,
             'wire-consumer'],
 'C3-R248': ['UNKNOWN',
             'integrated-blocker-receipt',
             'compute/pipeline/prompts.py',
             'verify_disk_index',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer',
             'Prompt registry: content-addressed distribution, never authoring (PIPE-001)',
             'GEN-C3-R248',
             'PATH-RESOLVED',
             False,
             'compute/pipeline/prompts.py',
             3,
             'wire-consumer'],
 'C3-R249': ['UNKNOWN',
             'integrated-blocker-receipt',
             'compute/pipeline/artifact_cache.py',
             'invalidate',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer',
             'Content-addressed artifact cache for deterministic units',
             'GEN-C3-R249',
             'PATH-RESOLVED',
             True,
             'compute/pipeline/artifact_cache.py',
             3,
             'wire-consumer'],
 'C3-R250': ['UNKNOWN',
             'integrated-blocker-receipt',
             'compute/pipeline/receipt_export.py',
             'export_intoto_statement',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer',
             'Sealed run-receipt export to in-toto/SLSA interop format',
             'GEN-C3-R250',
             'PATH-RESOLVED',
             True,
             'compute/pipeline/receipt_export.py',
             3,
             'wire-consumer'],
 'C3-R251': ['UNKNOWN',
             'integrated-blocker-receipt',
             'compute/pipeline/wave_reconcile.py',
             'load_falsification_entries',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer',
             'Wave accounting reconciliation CLI',
             'GEN-C3-R251',
             'PATH-RESOLVED',
             True,
             'compute/pipeline/wave_reconcile.py',
             3,
             'wire-consumer'],
 'C3-R252': ['UNKNOWN',
             'integrated-blocker-receipt',
             'compute/pipeline/live_adapters.py',
             'DeepSeekDirectAdapter',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer',
             'Live provider adapters for pipeline --live mode',
             'GEN-C3-R252',
             'PATH-RESOLVED',
             True,
             'compute/pipeline/live_adapters.py',
             3,
             'wire-consumer'],
 'C3-R253': ['UNKNOWN',
             'integrated-blocker-receipt',
             'compute/twotier/src/lib.rs',
             'escalated_brief_without_failure_note_still_well_formed',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer',
             'Two-tier model routing + failure-triggered escalation policy (Rust)',
             'GEN-C3-R253',
             'PATH-RESOLVED',
             True,
             'compute/twotier/src/lib.rs',
             3,
             'wire-consumer'],
 'C3-R254': ['UNKNOWN',
             'integrated-blocker-receipt',
             'compute/etl-scaffold/krx-etl/src/pipeline.rs',
             'pipeline',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer',
             'Typed ETL pipeline scaffold with sealed stage receipts + hash-chained lineage (Rust)',
             'GEN-C3-R254',
             'PATH-RESOLVED',
             True,
             'compute/etl-scaffold/krx-etl/src/lib.rs',
             3,
             'wire-consumer'],
 'C3-R255': ['UNKNOWN',
             'integrated-blocker-receipt',
             'compute/organelles/adapter.py',
             'handle_statusfile',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer',
             'Organelle-host surface adapter for compute capabilities (unix-socket JSON-lines)',
             'GEN-C3-R255',
             'PATH-RESOLVED',
             True,
             'compute/organelles/adapter.py',
             3,
             'wire-consumer'],
 'C3-R256': ['UNKNOWN',
             'integrated-blocker-receipt',
             'compute/operator-artifacts/track-k/gate_runner.py',
             'classify',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer',
             'Deterministic release-gate evidence collectors + gate evaluator (track-k)',
             'GEN-C3-R256',
             'PATH-RESOLVED',
             True,
             'compute/operator-artifacts/track-k/gate_runner.py',
             3,
             'wire-consumer'],
 'C3-R257': ['UNKNOWN',
             'integrated-blocker-receipt',
             'compute/operator-artifacts/track-g/media-tagger/tagger.py',
             'build_parser',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer',
             'Track-G operator micro-apps (6 deterministic CLI tools)',
             'GEN-C3-R257',
             'PATH-RESOLVED',
             True,
             'compute/operator-artifacts/track-g/media-tagger/tagger.py',
             3,
             'wire-consumer'],
 'C3-R258': ['UNKNOWN',
             'integrated-blocker-receipt',
             'compute/dogfood-inputs/track-c/contactnotes/contactnotes.py',
             'selftest',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer',
             'Contact-notes dogfood artifact (track-c)',
             'GEN-C3-R258',
             'PATH-RESOLVED',
             True,
             'compute/dogfood-inputs/track-c/contactnotes/contactnotes.py',
             3,
             'wire-consumer'],
 'C3-R259': ['UNKNOWN',
             'integrated-blocker-receipt',
             'free-compute-fabric/research/write_guard.py',
             'WriteGuardViolation',
             'git custody landing of non-git owner source + per-row acceptance suite + wired consumer '
             '(source present, acceptance UNKNOWN); wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite '
             'land wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'Guarded JSON dump for research state files (write-guard)',
             'GEN-C3-R259',
             'PATH-RESOLVED',
             True,
             'free-compute-fabric/research/write_guard.py',
             3,
             'wire-consumer'],
 'C3-R260': ['UNKNOWN',
             'integrated-blocker-receipt',
             'free-compute-fabric/THROUGHPUT-24-7-PLAN.md',
             'trial',
             'git custody landing of non-git owner source + per-row acceptance suite + wired consumer '
             '(source present, acceptance UNKNOWN); wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite '
             'land wiring patch or reachability test proving consumer, or exact blocker above clears first',
             "Free-compute 'machine' research-maintenance loop (per-cycle attack / checkpoint / merge / "
             'report script families)',
             'GEN-C3-R260',
             'PATH-PARTIAL',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             3,
             'wire-consumer'],
 'C3-R266': ['UNKNOWN',
             'integrated-blocker-receipt',
             'factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/ctcc-router/worker.js',
             'otDeterministicBatchId',
             'per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != '
             'verified; wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl '
             'denials not established in bound source (no firing); prerequisite land wiring patch or '
             'reachability test proving consumer, or exact blocker above clears first',
             'Heartbeat Merkle ingest + CoT event router (ctcc-router): shared-secret webhook routing, '
             'device batch ingest into D1 heartbeat_log with Merkle cascade and throttled KV latest-root, '
             'root/handshake inclusion proofs (proven/disproven + divergent leaf), OwnTracks receiver, '
             'ADD-only uid-deduped cot_events',
             'GEN-C3-R266',
             'PATH-RESOLVED',
             True,
             'factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/ctcc-router/worker.js',
             3,
             'wire-consumer'],
 'C3-R267': ['UNKNOWN',
             'integrated-blocker-receipt',
             'factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/translink-repeater/gtfsrt.js',
             'parseVehicleDescriptor',
             'per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != '
             'verified; wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl '
             'denials not established in bound source (no firing); prerequisite land wiring patch or '
             'reachability test proving consumer, or exact blocker above clears first',
             'Dependency-free GTFS-Realtime protobuf decoder + TransLink repeater worker',
             'GEN-C3-R267',
             'PATH-RESOLVED',
             True,
             'factory-takeover-2026-11-24/evidence-w23-24/stage164/rollback-only/translink-repeater/gtfsrt.js',
             3,
             'wire-consumer'],
 'C3-R268': ['UNKNOWN',
             'integrated-blocker-receipt',
             'factory-takeover-2026-11-24/evidence-w23-24/bkx079/proof-ledger/rs/src/main.rs',
             'cmd_checkpoint',
             'per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != '
             'verified; wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl '
             'denials not established in bound source (no firing); prerequisite land wiring patch or '
             'reachability test proving consumer, or exact blocker above clears first',
             'Proof Ledger PL-1 CLI (Rust): evidence protocol with '
             'claim/assert/verify/status/history/audit/export/inspect subcommands, canonical-JSON envelopes, '
             'Ed25519 wsign sealing, incremental projections, organelle adapter, probe execution; exit codes '
             '0/1/2/3/4/5 distinguish verified/verification-failed/usage/integrity/schema/probe-error',
             'GEN-C3-R268',
             'PATH-RESOLVED',
             True,
             'factory-takeover-2026-11-24/evidence-w23-24/bkx079/proof-ledger/rs/src/main.rs',
             3,
             'wire-consumer'],
 'C3-R269': ['UNKNOWN',
             'integrated-blocker-receipt',
             'factory-takeover-2026-11-24/queue-exec-parts-w15-16/scratch-A/gis-ws/crates/pt-absurd/src/workflow.rs',
             'sticky_against_later_out_of_window_cancel',
             'per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != '
             'verified; wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl '
             'denials not established in bound source (no firing); prerequisite land wiring patch or '
             'reachability test proving consumer, or exact blocker above clears first',
             'Human spend-intent cancel window (pt-absurd): WAL-first pending intents, recovery-key-only '
             'Ed25519 cancellations tethered to tx_hash+intent height, 10-finalized-block window with '
             'engine-stamped observed height, sticky cancel, deterministic TxOutcome replay',
             'GEN-C3-R269',
             'PATH-RESOLVED',
             False,
             'factory-takeover-2026-11-24/queue-exec-parts-w15-16/scratch-A/gis-ws/crates/pt-absurd/src/workflow.rs',
             3,
             'wire-consumer'],
 'C3-R270': ['UNKNOWN',
             'integrated-blocker-receipt',
             'factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-spine/src/lib.rs',
             'head_witness_detects_tail_truncation_on_open',
             'per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != '
             'verified; wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl '
             'denials not established in bound source (no firing); prerequisite land wiring patch or '
             'reachability test proving consumer, or exact blocker above clears first',
             'Mneme spine (as-found snapshot): immutable content-hash raw store + ternary assertion graph '
             'store with required raw-span provenance and validity intervals, hash-chained sig-sealed '
             'receipt chain verified on open, head-witness anti-truncation chain, receipt-order assertion '
             'enumeration',
             'GEN-C3-R270',
             'PATH-RESOLVED',
             True,
             'factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-spine/src/lib.rs',
             3,
             'wire-consumer'],
 'C3-R271': ['UNKNOWN',
             'integrated-blocker-receipt',
             'factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-rail/src/lib.rs',
             'settle_licensed_result',
             'per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != '
             'verified; wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl '
             'denials not established in bound source (no firing); prerequisite land wiring patch or '
             'reachability test proving consumer, or exact blocker above clears first',
             'Mneme rail: cross-scope access adjudication with exactly-bounded single-use per-call tokens '
             '(jti = grant handle), replay-as-verdict token redemption, redemption state rebuilt by '
             'replaying verified per-scope receipt chains (not process memory); FHE payment leg is a typed '
             'Unbuilt stub',
             'GEN-C3-R271',
             'PATH-RESOLVED',
             True,
             'factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-rail/src/lib.rs',
             3,
             'wire-consumer'],
 'C3-R272': ['UNKNOWN',
             'integrated-blocker-receipt',
             'factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-mcp/src/lib.rs',
             'require_granted_scopes',
             'per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != '
             'verified; wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl '
             'denials not established in bound source (no firing); prerequisite land wiring patch or '
             'reachability test proving consumer, or exact blocker above clears first',
             'Mneme MCP surface: gate-first MCP service composing boot/manual_resolve/recall/file_fact over '
             'existing Mneme units, per-scope grant validation refusing whole multi-scope calls on any '
             "out-of-grant scope, recall manifests appended to the surface's own lucidota-receipt/1 envelope "
             'chain',
             'GEN-C3-R272',
             'PATH-RESOLVED',
             False,
             'factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-mcp/src/lib.rs',
             3,
             'wire-consumer'],
 'C3-R273': ['UNKNOWN',
             'integrated-blocker-receipt',
             'factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-backfill/src/lib.rs',
             'parse_observed_ms',
             'per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != '
             'verified; wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl '
             'denials not established in bound source (no firing); prerequisite land wiring patch or '
             'reachability test proving consumer, or exact blocker above clears first',
             'Mneme backfill importer: bounded-slice read-only SQLite corpus import into a raw store with '
             'provenance refs (ouroboros:chunk:<id>), sha256 integrity refusal, exact reconciliation '
             'stored+replayed+refused == rows_read asserted before report',
             'GEN-C3-R273',
             'PATH-RESOLVED',
             True,
             'factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-backfill/src/lib.rs',
             3,
             'wire-consumer'],
 'C3-R274': ['UNKNOWN',
             'integrated-blocker-receipt',
             'factory-takeover-2026-11-24/before-mcp/receipt.server.py',
             '_read_and_validate_journal',
             'operator gate: Zack: key/ontology/personal-data decision — integration = decision packet + '
             'independent work around gate; wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite '
             'land wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'Pre-MCP stdio JSON-RPC servers (Python, stdlib-only): content-addressed receipt store with '
             '18-check verify and provenance chaining; capability-scoped shell (argv allowlist '
             'python3/git/curl/jq, constructed env, unprivileged uid drop with truthful DEGRADED reporting); '
             'workspace-confined filesystem (no delete, 1 MiB bound); SSRF-guarded web fetch; read-only '
             'OwnTracks/lifelog reader with explicit data_source/status/coverage on every result',
             'GEN-C3-R274',
             'PATH-RESOLVED',
             False,
             'factory-takeover-2026-11-24/before-mcp/receipt.server.py',
             3,
             'wire-consumer'],
 'C3-R275': ['UNKNOWN',
             'integrated-blocker-receipt',
             'factory-takeover-2026-11-24/rfc-omega-002/competition/candidates/candidate-a/src/main.rs',
             'op_issue_instrument',
             'per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != '
             'verified; wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl '
             'denials not established in bound source (no firing); prerequisite land wiring patch or '
             'reachability test proving consumer, or exact blocker above clears first',
             'RFC-Omega-002 competition: six candidate signed-SQLite record systems (canonical-JSON '
             'append-only rows, ADR-001 chain rule, Ed25519, TUF-profile deployment, stdio JSON-Lines '
             'governed adapter durable-before-response) plus a Python competition harness with workloads, '
             'gates, ground truth, and vulnerability reference',
             'GEN-C3-R275',
             'PATH-RESOLVED',
             True,
             'factory-takeover-2026-11-24/rfc-omega-002/competition/candidates/candidate-a/src/main.rs',
             3,
             'wire-consumer'],
 'C3-R276': ['UNKNOWN',
             'integrated-blocker-receipt',
             'factory-takeover-2026-11-24/throughput/executor.py',
             'assemble_context',
             'per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != '
             'verified; wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl '
             'denials not established in bound source (no firing); prerequisite land wiring patch or '
             'reachability test proving consumer, or exact blocker above clears first',
             'Throughput REDLINE executor + correction check-generation: per-provider RPM/TPM sliding-window '
             'governor with 429 park/failover (one retry), resumable step3-results.jsonl dispatch, and a '
             'deterministic correction pipeline (compile2/resolver/runner/detcheck) generating checks from '
             'corrections',
             'GEN-C3-R276',
             'PATH-RESOLVED',
             True,
             'factory-takeover-2026-11-24/throughput/executor.py',
             3,
             'wire-consumer'],
 'C3-R277': ['UNKNOWN',
             'integrated-blocker-receipt',
             'factory-takeover-2026-11-24/scratch-verify-wave4-s1718/verify_all.py',
             'run_wo174_fixture',
             'per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != '
             'verified; wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl '
             'denials not established in bound source (no firing); prerequisite land wiring patch or '
             'reachability test proving consumer, or exact blocker above clears first',
             'Destination-gate verifier ports (WO-088/166/167 et al.): typed Lease with per-field mismatch '
             'errors, trigger-shape-identical typed intents with occurrence-key replay suppression returning '
             'the original operation id, and a batch progress.txt crash-resume checkpoint (tmp+rename, '
             'sha-verified staged outputs)',
             'GEN-C3-R277',
             'PATH-RESOLVED',
             True,
             'factory-takeover-2026-11-24/scratch-verify-wave4-s1718/verify_all.py',
             3,
             'wire-consumer'],
 'C3-R278': ['UNKNOWN',
             'integrated-blocker-receipt',
             'factory-takeover-2026-11-24/queue-exec-parts-w15-16/scratch-E2/lib-001-a-star-search/src/lib.rs',
             'a_star_matches_dijkstra_with_zero_heuristic',
             'per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != '
             'verified; wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl '
             'denials not established in bound source (no firing); prerequisite land wiring patch or '
             'reachability test proving consumer, or exact blocker above clears first',
             'Queue library build wave (aggregate, per-crate unverified): 98+ single-purpose Rust library '
             'crates built in one queue wave — a-star-search, a2c-classifier, abba-runner, '
             'adhkey-core/crypto/statement/store, admission-gate-v2, adversarial-auditcore, agent-attest, '
             'agent-pool, aggregate-view, akv-core/graph/llm, anonymization-router, assembly + assembly '
             'phases 1–15 + epic, atelier, automation-hook, backup-drill, backwards-lookup-engine, '
             'battery-truth, behavioral-anomaly, boot-check, briteideas-core, budgeted-episode, '
             'capital-velocity-index, cf-adapter, clockprobe, cognition-hidden-info/voting, command-gate, '
             'cs-* and cute-* families, dst-sim, and others',
             'GEN-C3-R278',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             3,
             'wire-consumer'],
 'C3-R279': ['UNKNOWN',
             'integrated-blocker-receipt',
             'factory-takeover-2026-11-24/queue-exec-parts-w15-16/scratch-A/gis-ws/crates/pt-coin/src/lib.rs',
             'empty_tx_is_rejected',
             'per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != '
             'verified; wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl '
             'denials not established in bound source (no firing); prerequisite land wiring patch or '
             'reachability test proving consumer, or exact blocker above clears first',
             'GIS workspace (aggregate, per-crate unverified): 19-crate Rust workspace — go-ontology, '
             'pt-absurd (recorded separately), pt-api, pt-bridge-matrix, pt-bridge-odin, pt-cli, pt-coin '
             '(nullifier/SpentSet confidential-spend core used by pt-absurd), pt-core, pt-db (cancel-window '
             'WAL compaction + CAS GC), pt-diff, pt-extract, pt-mcp, pt-oracle, pt-organelle-core, pt-rank, '
             'pt-receipts, pt-scrapers, pt-tracker, pt-trufflepig — plus variant copies in scratch-A2 '
             '(gis-tree, pt-oracle, pt-snitch, vancan, vancan-payout) and scratch-B2 (fourthwheel, q351, '
             'q352)',
             'GEN-C3-R279',
             'PATH-RESOLVED',
             True,
             'factory-takeover-2026-11-24/queue-exec-parts-w15-16/scratch-A/gis-ws/crates/pt-db/src/compaction.rs',
             3,
             'wire-consumer'],
 'C3-R280': ['UNKNOWN',
             'integrated-blocker-receipt',
             'factory-takeover-2026-11-24/evidence-w17-18/lane-E-wizard-src-asfound-2026-11-24/store.rs',
             'insert_definition',
             'split evidence-* aggregate per harness with acceptance, or retire aggregate row (no single '
             'owner tree); wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt '
             'incl denials not established in bound source (no firing); prerequisite land wiring patch or '
             'reachability test proving consumer, or exact blocker above clears first',
             'Evidence-stage one-off harnesses and probes (aggregate): per-wave drill/probe/harness scripts '
             'across evidence-w11-12…w47-48 — wizard engine as-found (evidence-w17-18 lane-E: '
             'model/store/providers/engine/dsl), sdx-mcp server (evidence-w39-40, 396 lines Rust), '
             'matrix-send-location crate with stub-ingest tests (evidence-w31-32), replay-harness crate '
             '(evidence-w31-32), EXC/C2X/CCW queue-flush and ballot drills, capability-registry register '
             'generators (b2-capability-build gen_registers.py/build_fixtures.py)',
             'GEN-C3-R280',
             'PATH-RESOLVED',
             True,
             'factory-takeover-2026-11-24/evidence-w17-18/lane-E-wizard-src-asfound-2026-11-24/store.rs',
             3,
             'wire-consumer'],
 'C3-R282': ['UNKNOWN',
             'integrated-blocker-receipt',
             'organelles/crates/guardwire/src/lib.rs',
             'r19_sibling_malformed_provenance_refuses_the_run',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer',
             'Scenario wire (every kernel primitive on one governed wire; frozen ten scenarios)',
             'GEN-C3-R282',
             'PATH-RESOLVED',
             True,
             'organelles/crates/guardwire/src/main.rs',
             3,
             'wire-consumer'],
 'C3-R288': ['UNKNOWN',
             'integrated-blocker-receipt',
             'organelles/crates/guardwire-graph/tests/lane_c_integration.rs',
             'c1_r065_r286_r288_dispatcher_refuses_without_config',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer',
             'Executable manual policy (generated-manual clause set compiled + digest-pinned; dispatcher '
             'predicate enforcement)',
             'GEN-C3-R288',
             'PATH-PARTIAL',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)',
             3,
             'wire-consumer'],
 'C3-R291': ['UNKNOWN',
             'integrated-blocker-receipt',
             'organelles/crates/guardwire-graph/src/toolerr.rs',
             'agent_projection_never_carries_developer_fields',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer',
             'Provider error adapter tables (per-provider status normalization + shared kind/retry '
             'derivation + Retry-After parsing)',
             'GEN-C3-R291',
             'PATH-RESOLVED',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)',
             3,
             'wire-consumer'],
 'C3-R296': ['UNKNOWN',
             'integrated-blocker-receipt',
             'abolish-bureaucracy/starve/governance-loop/governance_loop.py',
             'resolve_production_signature',
             'production signed-pack activation not executed: wsig signing operator-held (Zack); '
             'governance-loop source present non-git; wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite '
             'land wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'eBPF-Jev fixed-point model pack — S8 dynamic governance loop (signed pack, lease-scoped '
             'activation, deterministic gate, drift escalation)',
             'GEN-C3-R296',
             'PATH-RESOLVED',
             True,
             'abolish-bureaucracy/starve/governance-loop/governance_loop.py',
             3,
             'wire-consumer'],
 'C4-R089': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R089',
             'custody: PATH-UNRESOLVED — integration = recovery+hash-pin or blocker/retire receipt; '
             'crash/replay/recovery UNKNOWN: kill/restart replay + idempotent recovery receipt not '
             'established in bound source (no firing); prerequisite land crash-replay test proving recovery '
             'without duplicate effects, or exact blocker above clears first',
             'workflow_executor',
             'GEN-C4-R089',
             'PATH-UNRESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             4,
             'crash/replay/recovery'],
 'C4-R113': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R113',
             'custody: EXTERNAL-NO-LOCAL-SOURCE — integration = recovery+hash-pin or blocker/retire receipt; '
             'crash/replay/recovery UNKNOWN: kill/restart replay + idempotent recovery receipt not '
             'established in bound source (no firing); prerequisite land crash-replay test proving recovery '
             'without duplicate effects, or exact blocker above clears first',
             'EMBER v1 daemon RETIRED',
             'GEN-C4-R113',
             'EXTERNAL-NO-LOCAL-SOURCE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             4,
             'crash/replay/recovery'],
 'C4-R116': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R116',
             'custody: EXTERNAL-NO-LOCAL-SOURCE — integration = recovery+hash-pin or blocker/retire receipt; '
             'crash/replay/recovery UNKNOWN: kill/restart replay + idempotent recovery receipt not '
             'established in bound source (no firing); prerequisite land crash-replay test proving recovery '
             'without duplicate effects, or exact blocker above clears first',
             'SCOUT recon agent v2',
             'GEN-C4-R116',
             'EXTERNAL-NO-LOCAL-SOURCE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             4,
             'crash/replay/recovery'],
 'C4-R117': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R117',
             'custody: EXTERNAL-NO-LOCAL-SOURCE — integration = recovery+hash-pin or blocker/retire receipt; '
             'crash/replay/recovery UNKNOWN: kill/restart replay + idempotent recovery receipt not '
             'established in bound source (no firing); prerequisite land crash-replay test proving recovery '
             'without duplicate effects, or exact blocker above clears first',
             'HERALD comms agent v2',
             'GEN-C4-R117',
             'EXTERNAL-NO-LOCAL-SOURCE',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)',
             4,
             'crash/replay/recovery'],
 'C4-R119': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R119',
             'custody: EXTERNAL-NO-LOCAL-SOURCE — integration = recovery+hash-pin or blocker/retire receipt; '
             'crash/replay/recovery UNKNOWN: kill/restart replay + idempotent recovery receipt not '
             'established in bound source (no firing); prerequisite land crash-replay test proving recovery '
             'without duplicate effects, or exact blocker above clears first',
             'TIDE watcher agent v2',
             'GEN-C4-R119',
             'EXTERNAL-NO-LOCAL-SOURCE',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)',
             4,
             'crash/replay/recovery'],
 'C4-R163': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R163',
             'custody: TOKEN-DIR — integration = recovery+hash-pin or blocker/retire receipt; '
             'crash/replay/recovery UNKNOWN: kill/restart replay + idempotent recovery receipt not '
             'established in bound source (no firing); prerequisite land crash-replay test proving recovery '
             'without duplicate effects, or exact blocker above clears first',
             'soleita organelle (codon so)',
             'GEN-C4-R163',
             'TOKEN-DIR',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             4,
             'crash/replay/recovery'],
 'C4-R176': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R176',
             'custody: PATH-UNRESOLVED — integration = recovery+hash-pin or blocker/retire receipt; '
             'crash/replay/recovery UNKNOWN: kill/restart replay + idempotent recovery receipt not '
             'established in bound source (no firing); prerequisite land crash-replay test proving recovery '
             'without duplicate effects, or exact blocker above clears first',
             'strategy_registry_and_pagerank_refresh_strategies',
             'GEN-C4-R176',
             'PATH-UNRESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             4,
             'crash/replay/recovery'],
 'C4-R177': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R177',
             'custody: CUSTODY-MISSING — integration = recovery+hash-pin or blocker/retire receipt; '
             'crash/replay/recovery UNKNOWN: kill/restart replay + idempotent recovery receipt not '
             'established in bound source (no firing); prerequisite land crash-replay test proving recovery '
             'without duplicate effects, or exact blocker above clears first',
             'inference_metrics_and_budget_gate',
             'GEN-C4-R177',
             'CUSTODY-MISSING',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             4,
             'crash/replay/recovery'],
 'C4-R183': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R183',
             'custody: PATH-UNRESOLVED — integration = recovery+hash-pin or blocker/retire receipt; '
             'crash/replay/recovery UNKNOWN: kill/restart replay + idempotent recovery receipt not '
             'established in bound source (no firing); prerequisite land crash-replay test proving recovery '
             'without duplicate effects, or exact blocker above clears first',
             'composition_and_strategy_selection',
             'GEN-C4-R183',
             'PATH-UNRESOLVED',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)',
             4,
             'crash/replay/recovery'],
 'C5-R089': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R089',
             'custody: PATH-UNRESOLVED — integration = recovery+hash-pin or blocker/retire receipt; '
             'trace/transport-equivalence UNKNOWN: two-transport trace equivalence + comparator-mutation '
             'control not established in bound source (no firing); prerequisite land equivalence harness '
             'with mutation control proving transports agree, or exact blocker above clears first',
             'workflow_executor',
             'GEN-C5-R089',
             'PATH-UNRESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             5,
             'trace/transport-equivalence'],
 'C5-R113': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R113',
             'custody: EXTERNAL-NO-LOCAL-SOURCE — integration = recovery+hash-pin or blocker/retire receipt; '
             'trace/transport-equivalence UNKNOWN: two-transport trace equivalence + comparator-mutation '
             'control not established in bound source (no firing); prerequisite land equivalence harness '
             'with mutation control proving transports agree, or exact blocker above clears first',
             'EMBER v1 daemon RETIRED',
             'GEN-C5-R113',
             'EXTERNAL-NO-LOCAL-SOURCE',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)',
             5,
             'trace/transport-equivalence'],
 'C5-R116': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R116',
             'custody: EXTERNAL-NO-LOCAL-SOURCE — integration = recovery+hash-pin or blocker/retire receipt; '
             'trace/transport-equivalence UNKNOWN: two-transport trace equivalence + comparator-mutation '
             'control not established in bound source (no firing); prerequisite land equivalence harness '
             'with mutation control proving transports agree, or exact blocker above clears first',
             'SCOUT recon agent v2',
             'GEN-C5-R116',
             'EXTERNAL-NO-LOCAL-SOURCE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             5,
             'trace/transport-equivalence'],
 'C5-R117': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R117',
             'custody: EXTERNAL-NO-LOCAL-SOURCE — integration = recovery+hash-pin or blocker/retire receipt; '
             'trace/transport-equivalence UNKNOWN: two-transport trace equivalence + comparator-mutation '
             'control not established in bound source (no firing); prerequisite land equivalence harness '
             'with mutation control proving transports agree, or exact blocker above clears first',
             'HERALD comms agent v2',
             'GEN-C5-R117',
             'EXTERNAL-NO-LOCAL-SOURCE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             5,
             'trace/transport-equivalence'],
 'C5-R119': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R119',
             'custody: EXTERNAL-NO-LOCAL-SOURCE — integration = recovery+hash-pin or blocker/retire receipt; '
             'trace/transport-equivalence UNKNOWN: two-transport trace equivalence + comparator-mutation '
             'control not established in bound source (no firing); prerequisite land equivalence harness '
             'with mutation control proving transports agree, or exact blocker above clears first',
             'TIDE watcher agent v2',
             'GEN-C5-R119',
             'EXTERNAL-NO-LOCAL-SOURCE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             5,
             'trace/transport-equivalence'],
 'C5-R163': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R163',
             'custody: TOKEN-DIR — integration = recovery+hash-pin or blocker/retire receipt; '
             'trace/transport-equivalence UNKNOWN: two-transport trace equivalence + comparator-mutation '
             'control not established in bound source (no firing); prerequisite land equivalence harness '
             'with mutation control proving transports agree, or exact blocker above clears first',
             'soleita organelle (codon so)',
             'GEN-C5-R163',
             'TOKEN-DIR',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             5,
             'trace/transport-equivalence'],
 'C5-R176': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R176',
             'custody: PATH-UNRESOLVED — integration = recovery+hash-pin or blocker/retire receipt; '
             'trace/transport-equivalence UNKNOWN: two-transport trace equivalence + comparator-mutation '
             'control not established in bound source (no firing); prerequisite land equivalence harness '
             'with mutation control proving transports agree, or exact blocker above clears first',
             'strategy_registry_and_pagerank_refresh_strategies',
             'GEN-C5-R176',
             'PATH-UNRESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             5,
             'trace/transport-equivalence'],
 'C5-R177': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R177',
             'custody: CUSTODY-MISSING — integration = recovery+hash-pin or blocker/retire receipt; '
             'trace/transport-equivalence UNKNOWN: two-transport trace equivalence + comparator-mutation '
             'control not established in bound source (no firing); prerequisite land equivalence harness '
             'with mutation control proving transports agree, or exact blocker above clears first',
             'inference_metrics_and_budget_gate',
             'GEN-C5-R177',
             'CUSTODY-MISSING',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             5,
             'trace/transport-equivalence'],
 'C5-R183': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R183',
             'custody: PATH-UNRESOLVED — integration = recovery+hash-pin or blocker/retire receipt; '
             'trace/transport-equivalence UNKNOWN: two-transport trace equivalence + comparator-mutation '
             'control not established in bound source (no firing); prerequisite land equivalence harness '
             'with mutation control proving transports agree, or exact blocker above clears first',
             'composition_and_strategy_selection',
             'GEN-C5-R183',
             'PATH-UNRESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             5,
             'trace/transport-equivalence'],
 'C6-R089': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R089',
             'custody: PATH-UNRESOLVED — integration = recovery+hash-pin or blocker/retire receipt; '
             'build/negative-control-mutation UNKNOWN: clean build + negative-control mutation kill not '
             'established in bound source (no firing); prerequisite land build/negative-control test proving '
             'mutant is detected, or exact blocker above clears first',
             'workflow_executor',
             'GEN-C6-R089',
             'PATH-UNRESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             6,
             'build/negative-control-mutation'],
 'C6-R113': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R113',
             'custody: EXTERNAL-NO-LOCAL-SOURCE — integration = recovery+hash-pin or blocker/retire receipt; '
             'build/negative-control-mutation UNKNOWN: clean build + negative-control mutation kill not '
             'established in bound source (no firing); prerequisite land build/negative-control test proving '
             'mutant is detected, or exact blocker above clears first',
             'EMBER v1 daemon RETIRED',
             'GEN-C6-R113',
             'EXTERNAL-NO-LOCAL-SOURCE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             6,
             'build/negative-control-mutation'],
 'C6-R116': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R116',
             'custody: EXTERNAL-NO-LOCAL-SOURCE — integration = recovery+hash-pin or blocker/retire receipt; '
             'build/negative-control-mutation UNKNOWN: clean build + negative-control mutation kill not '
             'established in bound source (no firing); prerequisite land build/negative-control test proving '
             'mutant is detected, or exact blocker above clears first',
             'SCOUT recon agent v2',
             'GEN-C6-R116',
             'EXTERNAL-NO-LOCAL-SOURCE',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)',
             6,
             'build/negative-control-mutation'],
 'C6-R117': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R117',
             'custody: EXTERNAL-NO-LOCAL-SOURCE — integration = recovery+hash-pin or blocker/retire receipt; '
             'build/negative-control-mutation UNKNOWN: clean build + negative-control mutation kill not '
             'established in bound source (no firing); prerequisite land build/negative-control test proving '
             'mutant is detected, or exact blocker above clears first',
             'HERALD comms agent v2',
             'GEN-C6-R117',
             'EXTERNAL-NO-LOCAL-SOURCE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             6,
             'build/negative-control-mutation'],
 'C6-R119': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R119',
             'custody: EXTERNAL-NO-LOCAL-SOURCE — integration = recovery+hash-pin or blocker/retire receipt; '
             'build/negative-control-mutation UNKNOWN: clean build + negative-control mutation kill not '
             'established in bound source (no firing); prerequisite land build/negative-control test proving '
             'mutant is detected, or exact blocker above clears first',
             'TIDE watcher agent v2',
             'GEN-C6-R119',
             'EXTERNAL-NO-LOCAL-SOURCE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             6,
             'build/negative-control-mutation'],
 'C6-R163': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R163',
             'custody: TOKEN-DIR — integration = recovery+hash-pin or blocker/retire receipt; '
             'build/negative-control-mutation UNKNOWN: clean build + negative-control mutation kill not '
             'established in bound source (no firing); prerequisite land build/negative-control test proving '
             'mutant is detected, or exact blocker above clears first',
             'soleita organelle (codon so)',
             'GEN-C6-R163',
             'TOKEN-DIR',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             6,
             'build/negative-control-mutation'],
 'C6-R176': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R176',
             'custody: PATH-UNRESOLVED — integration = recovery+hash-pin or blocker/retire receipt; '
             'build/negative-control-mutation UNKNOWN: clean build + negative-control mutation kill not '
             'established in bound source (no firing); prerequisite land build/negative-control test proving '
             'mutant is detected, or exact blocker above clears first',
             'strategy_registry_and_pagerank_refresh_strategies',
             'GEN-C6-R176',
             'PATH-UNRESOLVED',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)',
             6,
             'build/negative-control-mutation'],
 'C6-R177': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R177',
             'custody: CUSTODY-MISSING — integration = recovery+hash-pin or blocker/retire receipt; '
             'build/negative-control-mutation UNKNOWN: clean build + negative-control mutation kill not '
             'established in bound source (no firing); prerequisite land build/negative-control test proving '
             'mutant is detected, or exact blocker above clears first',
             'inference_metrics_and_budget_gate',
             'GEN-C6-R177',
             'CUSTODY-MISSING',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)',
             6,
             'build/negative-control-mutation'],
 'C6-R183': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R183',
             'custody: PATH-UNRESOLVED — integration = recovery+hash-pin or blocker/retire receipt; '
             'build/negative-control-mutation UNKNOWN: clean build + negative-control mutation kill not '
             'established in bound source (no firing); prerequisite land build/negative-control test proving '
             'mutant is detected, or exact blocker above clears first',
             'composition_and_strategy_selection',
             'GEN-C6-R183',
             'PATH-UNRESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             6,
             'build/negative-control-mutation'],
 'C7-R002': ['UNKNOWN',
             'integrated-blocker-receipt',
             'organelles/crates/organelle-host/src/lib.rs',
             'EgressPolicy',
             'production-E2E UNKNOWN: production entrypoint end-to-end run + receipt incl denials not '
             'established in bound source (no firing); prerequisite land/run production E2E harness proving '
             'entrypoint-to-receipt path',
             'Host invocation pipeline (binding, egress gate, write-path resolution, one receipt per path '
             'incl. denials)',
             'GEN-C7-R002',
             'PATH-RESOLVED',
             True,
             'organelles/crates/organelle-host/src/lib.rs',
             7,
             'production-E2E'],
 'C7-R003': ['UNKNOWN',
             'integrated-blocker-receipt',
             'organelles/crates/organelle-host/src/receipt_log.rs',
             'mid_file_invalid_utf8_refuses_recovery_without_modifying_file',
             'production-E2E UNKNOWN: production entrypoint end-to-end run + receipt incl denials not '
             'established in bound source (no firing); prerequisite land/run production E2E harness proving '
             'entrypoint-to-receipt path',
             'ORL1 durable receipt log (fsync-before-id, torn-tail repair, anchor rewind detection)',
             'GEN-C7-R003',
             'PATH-RESOLVED',
             False,
             'organelles/crates/organelle-host/src/receipt_log.rs',
             7,
             'production-E2E'],
 'C7-R004': ['UNKNOWN',
             'integrated-blocker-receipt',
             'organelles/crates/organelle-host/src/receipt_log.rs',
             'mid_file_invalid_utf8_refuses_recovery_without_modifying_file',
             'production-E2E UNKNOWN: production entrypoint end-to-end run + receipt incl denials not '
             'established in bound source (no firing); prerequisite land/run production E2E harness proving '
             'entrypoint-to-receipt path',
             'Host group-commit batch API + EffectStateLog (host mirror of fabric DurableEffectLog)',
             'GEN-C7-R004',
             'PATH-RESOLVED',
             False,
             'organelles/crates/organelle-host/src/receipt_log.rs',
             7,
             'production-E2E'],
 'C7-R050': ['UNKNOWN',
             'integrated-blocker-receipt',
             'dispatch-fabric/crates/fabric-dispatch/src/orphan.rs',
             'overflow_and_existing_next_attempt_fail_closed',
             'production-E2E UNKNOWN: production entrypoint end-to-end run + receipt incl denials not '
             'established in bound source (no firing); prerequisite land/run production E2E harness proving '
             'entrypoint-to-receipt path',
             'Orphan recovery (lease-based, CAS via DurableState trait)',
             'GEN-C7-R050',
             'PATH-RESOLVED',
             True,
             'organelles/crates/fabric-dispatch/src/orphan.rs',
             7,
             'production-E2E'],
 'C7-R056': ['UNKNOWN',
             'integrated-blocker-receipt',
             'kernel-bench/graphapp/tests/governed_tests.rs',
             'smuggled_field_fails_admission_even_when_resealed',
             'production-E2E UNKNOWN: production entrypoint end-to-end run + receipt incl denials not '
             'established in bound source (no firing); prerequisite land/run production E2E harness proving '
             'entrypoint-to-receipt path',
             'Graphapp engine (deterministic tick engine, snapshot isolation, counted host injection)',
             'GEN-C7-R056',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R057': ['UNKNOWN',
             'integrated-blocker-receipt',
             'kernel-bench/graphapp/tests/governed_tests.rs',
             'smuggled_field_fails_admission_even_when_resealed',
             'production-E2E UNKNOWN: production entrypoint end-to-end run + receipt incl denials not '
             'established in bound source (no firing); prerequisite land/run production E2E harness proving '
             'entrypoint-to-receipt path',
             'Graphapp classes (PageRank / Ledger / Counter actor classes)',
             'GEN-C7-R057',
             'PATH-RESOLVED',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R058': ['UNKNOWN',
             'integrated-blocker-receipt',
             'kernel-bench/graphapp/tests/governed_tests.rs',
             'smuggled_field_fails_admission_even_when_resealed',
             'production-E2E UNKNOWN: production entrypoint end-to-end run + receipt incl denials not '
             'established in bound source (no firing); prerequisite land/run production E2E harness proving '
             'entrypoint-to-receipt path',
             'Graphapp self-correction substrate (versioned invalidation, cone-local recompute, from-scratch '
             'oracle)',
             'GEN-C7-R058',
             'PATH-RESOLVED',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R059': ['UNKNOWN',
             'integrated-blocker-receipt',
             'kernel-bench/graphapp/tests/governed_tests.rs',
             'smuggled_field_fails_admission_even_when_resealed',
             'production-E2E UNKNOWN: production entrypoint end-to-end run + receipt incl denials not '
             'established in bound source (no firing); prerequisite land/run production E2E harness proving '
             'entrypoint-to-receipt path',
             'Graphapp Governor (merge governance: permission classes, grants, sealed decisions)',
             'GEN-C7-R059',
             'PATH-RESOLVED',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R060': ['UNKNOWN',
             'integrated-blocker-receipt',
             'kernel-bench/graphapp/tests/governed_tests.rs',
             'smuggled_field_fails_admission_even_when_resealed',
             'production-E2E UNKNOWN: production entrypoint end-to-end run + receipt incl denials not '
             'established in bound source (no firing); prerequisite land/run production E2E harness proving '
             'entrypoint-to-receipt path',
             'Graphapp kernel export (Governor decisions transcribed into ref-guards records/claims law)',
             'GEN-C7-R060',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R068': ['UNKNOWN',
             'integrated-blocker-receipt',
             'litebox-organelle-host/src/manifest.rs',
             'auth_malformed_hex_and_max_expiry_error_not_panic',
             'operator gate: Zack: key/ontology/personal-data decision — integration = decision packet + '
             'independent work around gate; production-E2E UNKNOWN: production entrypoint end-to-end run + '
             'receipt incl denials not established in bound source (no firing); prerequisite land/run '
             'production E2E harness proving entrypoint-to-receipt path, or exact blocker above clears first',
             'signed_run_manifest_auth',
             'GEN-C7-R068',
             'PATH-RESOLVED',
             True,
             'litebox-organelle-host/src/manifest.rs',
             7,
             'production-E2E'],
 'C7-R070': ['UNKNOWN',
             'integrated-blocker-receipt',
             'litebox-organelle-host/src/tarball.rs',
             'truncated_elf_fails_closed',
             'production-E2E UNKNOWN: production entrypoint end-to-end run + receipt incl denials not '
             'established in bound source (no firing); prerequisite land/run production E2E harness proving '
             'entrypoint-to-receipt path',
             'guest_tarball_build',
             'GEN-C7-R070',
             'PATH-RESOLVED',
             True,
             'litebox-organelle-host/src/tarball.rs',
             7,
             'production-E2E'],
 'C7-R071': ['UNKNOWN',
             'integrated-blocker-receipt',
             'litebox-organelle-host/src/organelle_impl.rs',
             'litebox_host_organelle',
             'litebox_shim_linux path dep does not compile (E0433 path::Arg, outside owner); fix import/pin '
             'then run nim296_rows66_71 cargo test; production-E2E UNKNOWN: production entrypoint end-to-end '
             'run + receipt incl denials not established in bound source (no firing); prerequisite land/run '
             'production E2E harness proving entrypoint-to-receipt path, or exact blocker above clears first',
             'litebox_host_organelle',
             'GEN-C7-R071',
             'PATH-RESOLVED',
             False,
             'litebox-organelle-host/src/organelle_impl.rs',
             7,
             'production-E2E'],
 'C7-R072': ['UNKNOWN',
             'integrated-blocker-receipt',
             'canon/src/cjson.rs',
             'u64_beyond_i64_rejected',
             'production-E2E UNKNOWN: production entrypoint end-to-end run + receipt incl denials not '
             'established in bound source (no firing); prerequisite land/run production E2E harness proving '
             'entrypoint-to-receipt path',
             'hash_chained_normative_store',
             'GEN-C7-R072',
             'PATH-RESOLVED',
             True,
             'canon/src/store.rs',
             7,
             'production-E2E'],
 'C7-R073': ['UNKNOWN',
             'integrated-blocker-receipt',
             'canon/src/context.rs',
             'receipt_deterministic_given_inputs',
             'production-E2E UNKNOWN: production entrypoint end-to-end run + receipt incl denials not '
             'established in bound source (no firing); prerequisite land/run production E2E harness proving '
             'entrypoint-to-receipt path',
             'context_receipt',
             'GEN-C7-R073',
             'PATH-RESOLVED',
             True,
             'canon/src/context.rs',
             7,
             'production-E2E'],
 'C7-R074': ['UNKNOWN',
             'integrated-blocker-receipt',
             'canon/src/deploy.rs',
             'wrong_embedded_key_is_unknown',
             'production-E2E UNKNOWN: production entrypoint end-to-end run + receipt incl denials not '
             'established in bound source (no firing); prerequisite land/run production E2E harness proving '
             'entrypoint-to-receipt path',
             'signed_deployment_identity_manifest',
             'GEN-C7-R074',
             'PATH-RESOLVED',
             True,
             'canon/src/deploy.rs',
             7,
             'production-E2E'],
 'C7-R075': ['UNKNOWN',
             'integrated-blocker-receipt',
             'canon/src/organelle.rs',
             'registers_and_serves_through_host_with_receipts',
             'production-E2E UNKNOWN: production entrypoint end-to-end run + receipt incl denials not '
             'established in bound source (no firing); prerequisite land/run production E2E harness proving '
             'entrypoint-to-receipt path',
             'canon_organelle',
             'GEN-C7-R075',
             'PATH-RESOLVED',
             True,
             'canon/src/organelle.rs',
             7,
             'production-E2E'],
 'C7-R090': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'recordEnvelopeRejection',
             'authorized NIM serving probe + served-model attestation for this model (no firing in this '
             'lane); listing/consumer refs verified offline, listing != serving; production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first',
             'Nvidia NIM chat other model IDs',
             'GEN-C7-R090',
             'PROVIDER-MODEL',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R091': ['UNKNOWN',
             'integrated-blocker-receipt',
             '/opt/hatch/connectors/github/CONNECTOR.md',
             'Connect the account',
             'live connector status probe outside lane authorization (no live probe in this lane); connector '
             'custody/docs verified offline; production-E2E UNKNOWN: production entrypoint end-to-end run + '
             'receipt incl denials not established in bound source (no firing); prerequisite land/run '
             'production E2E harness proving entrypoint-to-receipt path, or exact blocker above clears first',
             'GitHub MCP connector',
             'GEN-C7-R091',
             'CONNECTOR',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R092': ['UNKNOWN',
             'integrated-blocker-receipt',
             '/opt/hatch/connectors/google_drive/CONNECTOR.md',
             'Google Drive',
             'live connector status probe outside lane authorization (no live probe in this lane); connector '
             'custody/docs verified offline; production-E2E UNKNOWN: production entrypoint end-to-end run + '
             'receipt incl denials not established in bound source (no firing); prerequisite land/run '
             'production E2E harness proving entrypoint-to-receipt path, or exact blocker above clears first',
             'Google Drive connector',
             'GEN-C7-R092',
             'CONNECTOR',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R099': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'serving probe requires authorized NIM call (lane forbidden to fire); consumer refs verified '
             'offline; production-E2E UNKNOWN: production entrypoint end-to-end run + receipt incl denials '
             'not established in bound source (no firing); prerequisite land/run production E2E harness '
             'proving entrypoint-to-receipt path, or exact blocker above clears first',
             'Nvidia NIM chat nvidia/nemotron-3-ultra-550b-a55b',
             'GEN-C7-R099',
             'PROVIDER-MODEL',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R100': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'serving probe requires authorized NIM call (lane forbidden to fire); consumer refs verified '
             'offline; production-E2E UNKNOWN: production entrypoint end-to-end run + receipt incl denials '
             'not established in bound source (no firing); prerequisite land/run production E2E harness '
             'proving entrypoint-to-receipt path, or exact blocker above clears first',
             'Nvidia NIM chat nvidia/nemotron-3.5-lightning-30b-a3b',
             'GEN-C7-R100',
             'PROVIDER-MODEL',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R101': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'authorized NIM serving probe + served-model attestation for this model (no firing in this '
             'lane); listing/consumer refs verified offline, listing != serving; production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first',
             'Nvidia NIM chat nvidia/nemotron-3.5-bolt-e4b',
             'GEN-C7-R101',
             'PROVIDER-MODEL',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R102': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'authorized NIM serving probe + served-model attestation for this model (no firing in this '
             'lane); listing/consumer refs verified offline, listing != serving; production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first',
             'Nvidia NIM chat poolside/laguna-xs-2.1',
             'GEN-C7-R102',
             'PROVIDER-MODEL',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R103': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'exact prerequisite: authorized NIM serving probe + served-model attestation for nano-omni '
             '(firing lane owns, this lane no firing); true P203; production-E2E UNKNOWN: production '
             'entrypoint end-to-end run + receipt incl denials not established in bound source (no firing); '
             'prerequisite land/run production E2E harness proving entrypoint-to-receipt path, or exact '
             'blocker above clears first',
             'Nvidia NIM chat nvidia/nemotron-3-nano-omni-30b-a3b-reasoning',
             'GEN-C7-R103',
             'PROVIDER-MODEL',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R104': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'exact prerequisite: authorized NIM serving probe + served-model attestation for super-vl-120b '
             '(firing lane owns); true P204; C1 slot reuses C2 adjudication 08a5216; production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first',
             'Nvidia NIM chat nvidia/nemotron-3.5-super-vl-120b-a12b',
             'GEN-C7-R104',
             'PROVIDER-MODEL',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R105': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'authorized NIM serving probe + served-model attestation for this model (no firing in this '
             'lane); listing/consumer refs verified offline, listing != serving; content registry_id '
             'nvidia-nim-chat-gemma-4-31b-it mismatches calls/prompt nvidia-nim-chat-gemma-4-31b (pinned in '
             'probe); production-E2E UNKNOWN: production entrypoint end-to-end run + receipt incl denials '
             'not established in bound source (no firing); prerequisite land/run production E2E harness '
             'proving entrypoint-to-receipt path, or exact blocker above clears first',
             'Nvidia NIM chat google/gemma-4-31b-it',
             'GEN-C7-R105',
             'PROVIDER-MODEL',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R106': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'authorized NIM serving probe + served-model attestation for this model (no firing in this '
             'lane); listing/consumer refs verified offline, listing != serving; production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first',
             'Nvidia NIM chat meta/muse-glimmer-30b',
             'GEN-C7-R106',
             'PROVIDER-MODEL',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R107': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'exact prerequisite: authorized NIM serving probe + served-model attestation for glm-5.3-flash '
             '(firing lane owns, this lane no firing); true P207; production-E2E UNKNOWN: production '
             'entrypoint end-to-end run + receipt incl denials not established in bound source (no firing); '
             'prerequisite land/run production E2E harness proving entrypoint-to-receipt path, or exact '
             'blocker above clears first',
             'Nvidia NIM chat z-ai/glm-5.3-flash',
             'GEN-C7-R107',
             'PROVIDER-MODEL',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R114': ['UNKNOWN',
             'integrated-blocker-receipt',
             'custom-connectors/custom.legacy-cloudflare/CONNECTOR.md',
             'Cloudflare',
             'live connector status probe outside lane authorization + production consumer wiring; connector '
             'custody/docs offline only; production-E2E UNKNOWN: production entrypoint end-to-end run + '
             'receipt incl denials not established in bound source (no firing); prerequisite land/run '
             'production E2E harness proving entrypoint-to-receipt path, or exact blocker above clears first',
             'GATE gateway agent v2',
             'GEN-C7-R114',
             'CONNECTOR',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R115': ['UNKNOWN',
             'integrated-blocker-receipt',
             'apploop-wiring/keeper/config.json',
             'command_argv',
             'custody: TOKEN-DIR — integration = recovery+hash-pin or blocker/retire receipt; production-E2E '
             'UNKNOWN: production entrypoint end-to-end run + receipt incl denials not established in bound '
             'source (no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt '
             'path, or exact blocker above clears first',
             'KEEPER local-ops agent v2',
             'GEN-C7-R115',
             'TOKEN-DIR',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R117': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R117',
             'custody: EXTERNAL-NO-LOCAL-SOURCE — integration = recovery+hash-pin or blocker/retire receipt; '
             'production-E2E UNKNOWN: production entrypoint end-to-end run + receipt incl denials not '
             'established in bound source (no firing); prerequisite land/run production E2E harness proving '
             'entrypoint-to-receipt path, or exact blocker above clears first',
             'HERALD comms agent v2',
             'GEN-C7-R117',
             'EXTERNAL-NO-LOCAL-SOURCE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R170': ['UNKNOWN',
             'integrated-blocker-receipt',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-core/src/policy.rs',
             'eviction_removes_oldest_lowest_priority',
             'Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs '
             'OPERATION-LOUISIANA) + git custody landing; production-E2E UNKNOWN: production entrypoint '
             'end-to-end run + receipt incl denials not established in bound source (no firing); '
             'prerequisite land/run production E2E harness proving entrypoint-to-receipt path, or exact '
             'blocker above clears first',
             'ready_queue',
             'GEN-C7-R170',
             'PATH-RESOLVED',
             True,
             'louisiana-staging-merge/crates/luci2ota-core/src/policy.rs',
             7,
             'production-E2E'],
 'C7-R171': ['UNKNOWN',
             'integrated-blocker-receipt',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer2/tests/workflow2.rs',
             'check11_predicate_on_unknown_port_rejected',
             'Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs '
             'OPERATION-LOUISIANA) + git custody landing; production-E2E UNKNOWN: production entrypoint '
             'end-to-end run + receipt incl denials not established in bound source (no firing); '
             'prerequisite land/run production E2E harness proving entrypoint-to-receipt path, or exact '
             'blocker above clears first',
             'workflow_spec_v2_typed_port_graph_validation',
             'GEN-C7-R171',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R172': ['UNKNOWN',
             'integrated-blocker-receipt',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer2/src/workflow.rs',
             'validate_with_policy_record',
             'recover 7 workflow fixture originals (migration tests 1/3, 2 NotFound) + Louisiana '
             'merge-target/git custody decision; production-E2E UNKNOWN: production entrypoint end-to-end '
             'run + receipt incl denials not established in bound source (no firing); prerequisite land/run '
             'production E2E harness proving entrypoint-to-receipt path, or exact blocker above clears first',
             'workflow_spec_v1_and_v1_to_v2_conversion',
             'GEN-C7-R172',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R173': ['UNKNOWN',
             'integrated-blocker-receipt',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer2/src/lib.rs',
             'provenance_graph_rejects_ungrounded_nodes_and_detects_contradictions',
             'operator gate: Zack: key/ontology/personal-data decision — integration = decision packet + '
             'independent work around gate; production-E2E UNKNOWN: production entrypoint end-to-end run + '
             'receipt incl denials not established in bound source (no firing); prerequisite land/run '
             'production E2E harness proving entrypoint-to-receipt path, or exact blocker above clears first',
             'ontology_compilation_go50_d25_c25',
             'GEN-C7-R173',
             'PATH-RESOLVED',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R174': ['UNKNOWN',
             'integrated-blocker-receipt',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer2/src/graph.rs',
             'duplicate_node_rejected_not_overwritten',
             'Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs '
             'OPERATION-LOUISIANA) + git custody landing; production-E2E UNKNOWN: production entrypoint '
             'end-to-end run + receipt incl denials not established in bound source (no firing); '
             'prerequisite land/run production E2E harness proving entrypoint-to-receipt path, or exact '
             'blocker above clears first',
             'provenance_graph',
             'GEN-C7-R174',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R175': ['UNKNOWN',
             'integrated-blocker-receipt',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-runtime/src/tests.rs',
             'ra09_unauthorized_contest_records_nothing',
             'Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs '
             'OPERATION-LOUISIANA) + git custody landing; production-E2E UNKNOWN: production entrypoint '
             'end-to-end run + receipt incl denials not established in bound source (no firing); '
             'prerequisite land/run production E2E harness proving entrypoint-to-receipt path, or exact '
             'blocker above clears first',
             'system1_engine_intake_routing',
             'GEN-C7-R175',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R176': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R176',
             'custody: PATH-UNRESOLVED — integration = recovery+hash-pin or blocker/retire receipt; '
             'production-E2E UNKNOWN: production entrypoint end-to-end run + receipt incl denials not '
             'established in bound source (no firing); prerequisite land/run production E2E harness proving '
             'entrypoint-to-receipt path, or exact blocker above clears first',
             'strategy_registry_and_pagerank_refresh_strategies',
             'GEN-C7-R176',
             'PATH-UNRESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R178': ['UNKNOWN',
             'integrated-blocker-receipt',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-runtime/src/memory_adapters.rs',
             'corrupt_for_test',
             'Zack merge-target decision for recovered Louisiana tree + git custody landing; production-E2E '
             'UNKNOWN: production entrypoint end-to-end run + receipt incl denials not established in bound '
             'source (no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt '
             'path, or exact blocker above clears first',
             'runtime_memory_adapters_and_evidence_deref',
             'GEN-C7-R178',
             'PATH-PARTIAL',
             True,
             'louisiana-staging-merge/crates/luci2ota-runtime/src/memory_adapters.rs',
             7,
             'production-E2E'],
 'C7-R179': ['UNKNOWN',
             'integrated-blocker-receipt',
             'aggravated-98-wave2/louisiana-recovered/src/crates/router-empirical/tests/store_tests.rs',
             'missing_observations_are_a_queryable_set_difference',
             'production-E2E UNKNOWN: production entrypoint end-to-end run + receipt incl denials not '
             'established in bound source (no firing); prerequisite land/run production E2E harness proving '
             'entrypoint-to-receipt path',
             'empirical_intent_observation_store',
             'GEN-C7-R179',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R193': ['UNKNOWN',
             'integrated-blocker-receipt',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer3/src/lib.rs',
             'capability_lease_enforces_scope_expiry_tamper_and_revocation',
             'custody: source only in aggravated-98-wave2/louisiana-recovered (not git); layer3 lib tests '
             'verified 6/6 2026-12-24; prerequisite: canonical tree + git custody decision; production-E2E '
             'UNKNOWN: production entrypoint end-to-end run + receipt incl denials not established in bound '
             'source (no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt '
             'path, or exact blocker above clears first',
             'layer3_default_deny_and_capability_lease_broker',
             'GEN-C7-R193',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R288': ['UNKNOWN',
             'integrated-blocker-receipt',
             'organelles/crates/guardwire-graph/tests/lane_c_integration.rs',
             'c1_r065_r286_r288_dispatcher_refuses_without_config',
             'production-E2E UNKNOWN: production entrypoint end-to-end run + receipt incl denials not '
             'established in bound source (no firing); prerequisite land/run production E2E harness proving '
             'entrypoint-to-receipt path',
             'Executable manual policy (generated-manual clause set compiled + digest-pinned; dispatcher '
             'predicate enforcement)',
             'GEN-C7-R288',
             'PATH-PARTIAL',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R291': ['UNKNOWN',
             'integrated-blocker-receipt',
             'organelles/crates/guardwire-graph/src/toolerr.rs',
             'agent_projection_never_carries_developer_fields',
             'production-E2E UNKNOWN: production entrypoint end-to-end run + receipt incl denials not '
             'established in bound source (no firing); prerequisite land/run production E2E harness proving '
             'entrypoint-to-receipt path',
             'Provider error adapter tables (per-provider status normalization + shared kind/retry '
             'derivation + Retry-After parsing)',
             'GEN-C7-R291',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)',
             7,
             'production-E2E'],
 'C7-R296': ['UNKNOWN',
             'integrated-blocker-receipt',
             'abolish-bureaucracy/starve/governance-loop/governance_loop.py',
             'resolve_production_signature',
             'production signed-pack activation not executed: wsig signing operator-held (Zack); '
             'governance-loop source present non-git; production-E2E UNKNOWN: production entrypoint '
             'end-to-end run + receipt incl denials not established in bound source (no firing); '
             'prerequisite land/run production E2E harness proving entrypoint-to-receipt path, or exact '
             'blocker above clears first',
             'eBPF-Jev fixed-point model pack — S8 dynamic governance loop (signed pack, lease-scoped '
             'activation, deterministic gate, drift escalation)',
             'GEN-C7-R296',
             'PATH-RESOLVED',
             True,
             'abolish-bureaucracy/starve/governance-loop/governance_loop.py',
             7,
             'production-E2E']}

def load():
    led=list(csv.DictReader(open(BASE/"integration-ledger.csv")))
    by={r["call_id"]:r for r in led}
    gen_q={q["id"]:q for q in map(json.loads,open(BASE/"generated-quarantine/results.jsonl"))}
    gen_p={p["id"]:p for p in map(json.loads,open(BASE/"generated-prompts.jsonl"))}
    gen_i={r["id"]:r for r in csv.DictReader(open(BASE/"generated-index.csv"))}
    return led,by,gen_q,gen_p,gen_i
def field(prompt,name):
    m=re.search(rf"^- {re.escape(name)}: (.*)$",prompt,re.M)
    return m.group(1) if m else ""
def check(row_override=None,anchor_override=None):
    errs=[];checks=0
    led,by,gen_q,gen_p,gen_i=load()
    checks+=6
    if len(T)!=126: errs.append(f"table={len(T)} != 126")
    if Counter(v[1] for v in T.values())!=Counter({"integrated-blocker-receipt":126}):
        errs.append(f"status split {Counter(v[1] for v in T.values())} != 126 blocker")
    if Counter(v[0] for v in T.values())!=Counter({"UNKNOWN":126}):
        errs.append(f"adjudication split {Counter(v[0] for v in T.values())} != 126 UNKNOWN")
    if Counter(v[8] for v in T.values())!=Counter({True:104,False:22}):
        errs.append(f"explicit verdict split {Counter(v[8] for v in T.values())} stale")
    if Counter(v[10] for v in T.values())!=Counter({3: 55, 4: 9, 5: 9, 6: 9, 7: 44}):
        errs.append(f"cycle split {Counter(v[10] for v in T.values())} stale")
    checks+=8
    if len(gen_q)!=270 or Counter(q["status"] for q in gen_q.values())!=Counter({"ok":268,"error":2}):
        errs.append(f"quarantine denominator stale: {len(gen_q)} {Counter(q['status'] for q in gen_q.values())}")
    for jid in ("GEN-C3-R201","GEN-C3-R207"):
        if gen_q[jid]["status"]!="error" or gen_q[jid]["usable"]:
            errs.append(f"{jid} error pin stale")
        if by[jid.replace("GEN-","")]["status"] not in ("queued-generated","error-refire"):
            errs.append(f"{jid} ledger status {by[jid.replace('GEN-','')]['status']} unexpected")
    if len(gen_i)!=325 or len(gen_p)!=325:
        errs.append(f"generated index/prompts {len(gen_i)}/{len(gen_p)} != 325")
    not_fired=[k for k in gen_i if k not in gen_q]
    if len(not_fired)!=55:
        errs.append(f"not-fired denominator stale: {len(not_fired)} != 55")
    receipts=(W/"compute/lane-c-receipts/RECEIPTS-generated126.md").read_text(errors="ignore")
    for cid,(adj,status,af,anchor,blocker,name,jid,linkage,explicit,source_path,cycle,angle) in sorted(T.items()):
        slot=by.get(cid);checks+=1
        if not slot: errs.append(f"{cid} not in ledger");continue
        row=row_override if (row_override and cid==sorted(T)[0]) else int(slot["row"])
        q,p,ix=gen_q.get(jid),gen_p.get(jid),gen_i.get(jid);checks+=1
        if not q or not q["usable"] or q["finish_reason"]!="stop" or q["status"]!="ok":
            errs.append(f"{cid} {jid} not usable/stop in quarantine");continue
        verdicts=re.findall(r"VERDICT[:\s\u2014-]+(PROVEN|DISPROVEN|UNKNOWN)",q["content"],re.I)
        checks_list=[
            ("ledger source_job",slot["source_job"]==jid),
            ("ledger cycle/angle",int(slot["cycle"])==cycle and slot["angle"]==angle),
            ("prompt sha",hashlib.sha256(p["prompt"].encode()).hexdigest()==p["sha256"]==q["prompt_sha256"]==ix["sha256"]),
            ("prompt row",int(p["row"])==row and int(q["row"])==int(slot["row"]) and int(ix["row"])==int(slot["row"])),
            ("cycle",int(p["cycle"])==int(q["cycle"])==int(slot["cycle"])==cycle),
            ("angle",p["angle"]==q["angle"]==slot["angle"]==angle),
            ("source_path pin",p["source_path"]==ix["source_path"]==source_path),
            ("source existence",(W/source_path).exists() if source_path!=PLACEHOLDER else True),
            ("model",q["model_requested"]=="nvidia/nemotron-3.5-super-vl-120b-a12b"),
            ("content chars",int(q["content_chars"])==len(q["content"]) and len(q["content"])>1000),
            ("content UNKNOWN","UNKNOWN" in q["content"]),
            ("verdict pin",bool(verdicts)==explicit and (not verdicts or verdicts[-1].upper()=="UNKNOWN")),
            ("prompt name",field(p["prompt"],"Row")==f"{int(slot['row'])}/296. Name: {name}"),
            ("prompt owner",field(p["prompt"],"Owner").startswith(slot["owner"]+". Priority:")),
            ("prompt linkage",field(p["prompt"],"Linkage status").split(" \u2014")[0]==linkage),
            ("receipts row",cid in receipts and jid in receipts),
            ("ledger status",slot["status"] in ("queued-generated","queued-generated-custody","integrated-blocker-receipt")),
        ]
        for nm,ok in checks_list:
            checks+=1
            if not ok: errs.append(f"{cid} {jid} binding: {nm}")
        if anchor_override and cid==sorted(T)[0]: anchor=anchor_override
        checks+=1
        ap=Path(af) if Path(af).is_absolute() else W/af
        if not ap.exists() or anchor.lower() not in ap.read_text(errors="ignore").lower():
            errs.append(f"{cid} anchor missing: {anchor!r} in {af}")
        checks+=1
        if status=="integrated-blocker-receipt" and not blocker.strip():
            errs.append(f"{cid} blocker-receipt without exact blocker")
    return checks,errs
if __name__=="__main__":
    if "--self-test" in sys.argv:
        _,e1=check(row_override=999)
        _,e2=check(anchor_override="ANCHOR_THAT_DOES_NOT_EXIST_XYZ")
        assert any("prompt row" in e for e in e1),e1
        assert any("anchor missing" in e for e in e2),e2
        print("self-test PASS: permuted row binding and bogus anchor both detected")
    checks,errs=check()
    print(f"slots=126 (generated new usable) statuses={dict(Counter(v[1] for v in T.values()))} adjudication={dict(Counter(v[0] for v in T.values()))} cycles={dict(Counter(v[10] for v in T.values()))}")
    print(f"checks={checks} errors={len(errs)}")
    for e in errs: print("ERR",e)
    sys.exit(1 if errs else 0)
