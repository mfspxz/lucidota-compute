#!/usr/bin/env python3
"""C3 generated wire-consumer integration probe: 140 new usable slots.
No firing. Rechecked 2026-12-25: generated-quarantine/results.jsonl 144 =
142 ok/usable/stop + 2 error (GEN-C3-R201 embedded-null, GEN-C3-R207 HTTP502,
both still queued-generated, refire lane). Ok 142 = 2 prior integrated
(C3-R016/R026 qwen, probe_c4final31_gen2) + 140 new nemotron slots in T.
Generated denominator: index/prompts 325 = 144 quarantine attempts + 181
not fired (C3 55 + C7 99 + C4/C5/C6 custody 9+9+9); C7 generated = 99
queued (84 queued-generated + 15 queued-generated-custody), none fired.
New 140 ledger split at dispatch: 103 queued-generated + 37
queued-generated-custody; linkage PATH-RESOLVED 58, EXCHANGE-ROUTE 21,
PROVIDER-MODEL 11, CONNECTOR 8, custody/token/external/unresolved 40,
PATH-PARTIAL 2, SNAPSHOT 2, OWNER-ROOT 1 (see T). Source_path resolved
33/140, custody placeholder 107/140.
Binding per slot: ledger source_job/row/cycle/angle, generated index+
prompts id/cycle/row/angle/source_path/sha256, prompt sha256 recomputed ==
quarantine prompt_sha256, usable/stop/model, content_chars == len(content),
prompt Row name/owner/linkage vs T/ledger. Model verdicts: 114 explicit
VERDICT UNKNOWN + 26 no explicit verdict token (UNKNOWN in content, pinned);
no PROVEN/DISPROVEN model verdict in T.
Adjudication vs full source: 5 organelle ref-* rows DISPROVEN/integrated
(Full36 composition registration + surface-mcp build_production_host bins
refute excerpt-bound UNKNOWN, C3-R016/R026 precedent; residual acceptance/
receipt UNKNOWN recorded). Remaining 135 UNKNOWN/integrated-blocker-receipt:
wire-consumer (reachable production consumer + per-invocation receipt incl
denials) not established in bound source; blocker = prefilled custody/
operator-gate prerequisite, else inherited exact same-row prior-cycle
blocker-receipt blocker, else linkage-tailored serving/connector/custody/
wiring prerequisite. Anchor = same-row prior-cycle mechanism anchor from
lane-c probes (presence, not consumer/acceptance proof); 9 custody rows
(89,113,116,117,119,163,176,177,183) have no prior anchor, anchor pinned
to generated-index id. Text-only is not done: this probe + receipts +
commit are the artifact; blocker-receipt is not consumer closure.
Usage: probe_c3_generated140.py [--self-test]
"""
import csv, hashlib, json, re, sys
from collections import Counter
from pathlib import Path
W = Path.home() / "workspace"
BASE = W / "nim-2000-2026-12-24"
PLACEHOLDER = "(no resolved local source; custody/context only \u2014 do not invent file contents)"
# call_id -> [adjudication,status,anchor_file,anchor,blocker,name,job,linkage,explicit_verdict,source_path]
T = {'C3-R015': ['DISPROVEN',
             'integrated',
             'organelles/crates/organelle-composition/src/lib.rs',
             'reg!("ps", ref_payout_split::organelle())',
             'model UNKNOWN wire-consumer excerpt-bound; full source DISPROVES: Full36 organelle-composition registers '
             'ps and surface-mcp/rest/unix bins build_production_host; residual UNKNOWN: per-row acceptance suite + '
             'per-invocation receipt incl denials beyond registration presence',
             'Payout split (exact integer split + append-only verified ledger; real payouts refused by construction)',
             'GEN-C3-R015',
             'PATH-RESOLVED',
             True,
             'organelles/crates/ref-payout-split/src/lib.rs'],
 'C3-R017': ['DISPROVEN',
             'integrated',
             'organelles/crates/organelle-composition/src/lib.rs',
             'reg!("gd", ref_gtfs_rt_decode::organelle())',
             'model UNKNOWN wire-consumer excerpt-bound; full source DISPROVES: Full36 organelle-composition registers '
             'gd and surface-mcp/rest/unix bins build_production_host; residual UNKNOWN: per-row acceptance suite + '
             'per-invocation receipt incl denials beyond registration presence',
             'GTFS-RT decode (byte-parity Rust port of production JS)',
             'GEN-C3-R017',
             'PATH-RESOLVED',
             True,
             'organelles/crates/ref-gtfs-rt-decode/src/lib.rs'],
 'C3-R025': ['DISPROVEN',
             'integrated',
             'organelles/crates/organelle-composition/src/lib.rs',
             'reg!("gs", ref_graph_store::organelle())',
             'model UNKNOWN wire-consumer excerpt-bound; full source DISPROVES: Full36 organelle-composition registers '
             'gs and surface-mcp/rest/unix bins build_production_host; residual UNKNOWN: per-row acceptance suite + '
             'per-invocation receipt incl denials beyond registration presence',
             'Graph store (ternary assertions, temporal validity, byte-identical memory/SQLite backends)',
             'GEN-C3-R025',
             'PATH-RESOLVED',
             True,
             'organelles/crates/ref-graph-store/src/lib.rs'],
 'C3-R027': ['DISPROVEN',
             'integrated',
             'organelles/crates/organelle-composition/src/lib.rs',
             'reg!("tj", ref_template_engine::organelle())',
             'model UNKNOWN wire-consumer excerpt-bound; full source DISPROVES: Full36 organelle-composition registers '
             'tj and surface-mcp/rest/unix bins build_production_host; residual UNKNOWN: per-row acceptance suite + '
             'per-invocation receipt incl denials beyond registration presence',
             'Template engine (Jinja2 subset, byte-identical harvest from Regulator Router)',
             'GEN-C3-R027',
             'PATH-RESOLVED',
             True,
             'organelles/crates/ref-template-engine/src/lib.rs'],
 'C3-R028': ['DISPROVEN',
             'integrated',
             'organelles/crates/organelle-composition/src/lib.rs',
             'reg!("m0", ref_mem0_client::organelle())',
             'model UNKNOWN wire-consumer excerpt-bound; full source DISPROVES: Full36 organelle-composition registers '
             'm0 and surface-mcp/rest/unix bins build_production_host; residual UNKNOWN: per-row acceptance suite + '
             'per-invocation receipt incl denials beyond registration presence',
             'Mem0 client (version is caller data; add returns PENDING events, not memories)',
             'GEN-C3-R028',
             'PATH-RESOLVED',
             True,
             'organelles/crates/ref-mem0-client/src/lib.rs'],
 'C3-R056': ['UNKNOWN',
             'integrated-blocker-receipt',
             'kernel-bench/graphapp/tests/governed_tests.rs',
             'smuggled_field_fails_admission_even_when_resealed',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'Graphapp engine (deterministic tick engine, snapshot isolation, counted host injection)',
             'GEN-C3-R056',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R057': ['UNKNOWN',
             'integrated-blocker-receipt',
             'kernel-bench/graphapp/tests/governed_tests.rs',
             'smuggled_field_fails_admission_even_when_resealed',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'Graphapp classes (PageRank / Ledger / Counter actor classes)',
             'GEN-C3-R057',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R058': ['UNKNOWN',
             'integrated-blocker-receipt',
             'kernel-bench/graphapp/tests/governed_tests.rs',
             'smuggled_field_fails_admission_even_when_resealed',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'Graphapp self-correction substrate (versioned invalidation, cone-local recompute, from-scratch oracle)',
             'GEN-C3-R058',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R059': ['UNKNOWN',
             'integrated-blocker-receipt',
             'kernel-bench/graphapp/tests/governed_tests.rs',
             'smuggled_field_fails_admission_even_when_resealed',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'Graphapp Governor (merge governance: permission classes, grants, sealed decisions)',
             'GEN-C3-R059',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R060': ['UNKNOWN',
             'integrated-blocker-receipt',
             'kernel-bench/graphapp/tests/governed_tests.rs',
             'smuggled_field_fails_admission_even_when_resealed',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'Graphapp kernel export (Governor decisions transcribed into ref-guards records/claims law)',
             'GEN-C3-R060',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R068': ['UNKNOWN',
             'integrated-blocker-receipt',
             'litebox-organelle-host/src/manifest.rs',
             'auth_malformed_hex_and_max_expiry_error_not_panic',
             'operator gate: Zack: key/ontology/personal-data decision — integration = decision packet + independent '
             'work around gate; wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl '
             'denials not established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer, or exact blocker above clears first',
             'signed_run_manifest_auth',
             'GEN-C3-R068',
             'PATH-RESOLVED',
             True,
             'litebox-organelle-host/src/manifest.rs'],
 'C3-R070': ['UNKNOWN',
             'integrated-blocker-receipt',
             'litebox-organelle-host/src/tarball.rs',
             'truncated_elf_fails_closed',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'guest_tarball_build',
             'GEN-C3-R070',
             'PATH-RESOLVED',
             True,
             'litebox-organelle-host/src/tarball.rs'],
 'C3-R071': ['UNKNOWN',
             'integrated-blocker-receipt',
             'litebox-organelle-host/src/organelle_impl.rs',
             'litebox_host_organelle',
             'litebox_shim_linux path dep does not compile (E0433 path::Arg, outside owner); fix import/pin then run '
             'nim296_rows66_71 cargo test; wire-consumer UNKNOWN: reachable production consumer + per-invocation '
             'receipt incl denials not established in bound source (no firing); prerequisite land wiring patch or '
             'reachability test proving consumer, or exact blocker above clears first',
             'litebox_host_organelle',
             'GEN-C3-R071',
             'PATH-RESOLVED',
             True,
             'litebox-organelle-host/src/organelle_impl.rs'],
 'C3-R072': ['UNKNOWN',
             'integrated-blocker-receipt',
             'canon/src/cjson.rs',
             'u64_beyond_i64_rejected',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'hash_chained_normative_store',
             'GEN-C3-R072',
             'PATH-RESOLVED',
             True,
             'canon/src/store.rs'],
 'C3-R073': ['UNKNOWN',
             'integrated-blocker-receipt',
             'canon/src/context.rs',
             'receipt_deterministic_given_inputs',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'context_receipt',
             'GEN-C3-R073',
             'PATH-RESOLVED',
             True,
             'canon/src/context.rs'],
 'C3-R074': ['UNKNOWN',
             'integrated-blocker-receipt',
             'canon/src/deploy.rs',
             'wrong_embedded_key_is_unknown',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'signed_deployment_identity_manifest',
             'GEN-C3-R074',
             'PATH-RESOLVED',
             True,
             'canon/src/deploy.rs'],
 'C3-R075': ['UNKNOWN',
             'integrated-blocker-receipt',
             'canon/src/organelle.rs',
             'registers_and_serves_through_host_with_receipts',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'canon_organelle',
             'GEN-C3-R075',
             'PATH-RESOLVED',
             True,
             'canon/src/organelle.rs'],
 'C3-R080': ['UNKNOWN',
             'integrated-blocker-receipt',
             'absurd-leadtime/src/lib.rs',
             'weighted_percentile',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'leadtime_analytics',
             'GEN-C3-R080',
             'PATH-RESOLVED',
             True,
             'absurd-leadtime/src/lib.rs'],
 'C3-R081': ['UNKNOWN',
             'integrated-blocker-receipt',
             'evidence-desk-v03/evidence-desk-engine/src/engine.ts',
             'layer',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'deterministic_claim_checker',
             'GEN-C3-R081',
             'PATH-RESOLVED',
             False,
             'evidence-desk-v03/evidence-desk-engine/src/engine.ts'],
 'C3-R082': ['UNKNOWN',
             'integrated-blocker-receipt',
             'evidence-desk-v03/evidence-desk-engine/src/wink.ts',
             'winkProfile',
             'install evidence-desk-engine deps (network npm install, node_modules absent) then vitest run; source '
             'present, runtime unexecuted; wire-consumer UNKNOWN: reachable production consumer + per-invocation '
             'receipt incl denials not established in bound source (no firing); prerequisite land wiring patch or '
             'reachability test proving consumer, or exact blocker above clears first',
             'text_comparison_lenses_and_calibration',
             'GEN-C3-R082',
             'PATH-RESOLVED',
             False,
             'evidence-desk-v03/evidence-desk-engine/src/sota.ts'],
 'C3-R083': ['UNKNOWN',
             'integrated-blocker-receipt',
             'manualforge/src/main.rs',
             'malformed_block_is_meta_error_not_silence',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'manual_law_engine',
             'GEN-C3-R083',
             'PATH-RESOLVED',
             True,
             'manualforge/src/main.rs'],
 'C3-R084': ['UNKNOWN',
             'integrated-blocker-receipt',
             'manualforge/src/main.rs',
             'malformed_block_is_meta_error_not_silence',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'tier1_manual_generator',
             'GEN-C3-R084',
             'PATH-RESOLVED',
             True,
             'manualforge/src/main.rs'],
 'C3-R085': ['UNKNOWN',
             'integrated-blocker-receipt',
             'manualforge/src/main.rs',
             'malformed_block_is_meta_error_not_silence',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'manual_signing_wsig1',
             'GEN-C3-R085',
             'PATH-RESOLVED',
             False,
             'manualforge/src/main.rs'],
 'C3-R086': ['UNKNOWN',
             'integrated-blocker-receipt',
             'manualforge/src/main.rs',
             'malformed_block_is_meta_error_not_silence',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'clause_extraction_cli',
             'GEN-C3-R086',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R089': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R089',
             'custody: PATH-UNRESOLVED — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer '
             'UNKNOWN: reachable production consumer + per-invocation receipt incl denials not established in bound '
             'source (no firing); prerequisite land wiring patch or reachability test proving consumer, or exact '
             'blocker above clears first',
             'workflow_executor',
             'GEN-C3-R089',
             'PATH-UNRESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R090': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'recordEnvelopeRejection',
             'authorized NIM serving probe + served-model attestation for this model (no firing in this lane); '
             'listing/consumer refs verified offline, listing != serving; wire-consumer UNKNOWN: reachable production '
             'consumer + per-invocation receipt incl denials not established in bound source (no firing); prerequisite '
             'land wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'Nvidia NIM chat other model IDs',
             'GEN-C3-R090',
             'PROVIDER-MODEL',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R091': ['UNKNOWN',
             'integrated-blocker-receipt',
             '/opt/hatch/connectors/github/CONNECTOR.md',
             'Connect the account',
             'live connector status probe outside lane authorization (no live probe in this lane); connector '
             'custody/docs verified offline; wire-consumer UNKNOWN: reachable production consumer + per-invocation '
             'receipt incl denials not established in bound source (no firing); prerequisite land wiring patch or '
             'reachability test proving consumer, or exact blocker above clears first',
             'GitHub MCP connector',
             'GEN-C3-R091',
             'CONNECTOR',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R092': ['UNKNOWN',
             'integrated-blocker-receipt',
             '/opt/hatch/connectors/google_drive/CONNECTOR.md',
             'Google Drive',
             'live connector status probe outside lane authorization (no live probe in this lane); connector '
             'custody/docs verified offline; wire-consumer UNKNOWN: reachable production consumer + per-invocation '
             'receipt incl denials not established in bound source (no firing); prerequisite land wiring patch or '
             'reachability test proving consumer, or exact blocker above clears first',
             'Google Drive connector',
             'GEN-C3-R092',
             'CONNECTOR',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R093': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-take/build-v4.py',
             'iter_json_stream',
             'custody: CUSTODY-UNKNOWN — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer '
             'UNKNOWN: reachable production consumer + per-invocation receipt incl denials not established in bound '
             'source (no firing); prerequisite land wiring patch or reachability test proving consumer, or exact '
             'blocker above clears first',
             'full-take graph v4',
             'GEN-C3-R093',
             'CUSTODY-UNKNOWN',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R094': ['UNKNOWN',
             'integrated-blocker-receipt',
             'wave8-custody/cm/lucidota-cm-runtime/README.md',
             'LUCIDOTA Cognitive Multiplex / PROVE — runnable local reference (2026-10-25)',
             'custody: CUSTODY-UNKNOWN — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer '
             'UNKNOWN: reachable production consumer + per-invocation receipt incl denials not established in bound '
             'source (no firing); prerequisite land wiring patch or reachability test proving consumer, or exact '
             'blocker above clears first',
             'LUCIDOTA-CM reference bundle 2026-10-25',
             'GEN-C3-R094',
             'CUSTODY-UNKNOWN',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R095': ['UNKNOWN',
             'integrated-blocker-receipt',
             'wave8-custody/cm/lucidota-cm-runtime/cm.py',
             'inventory_sources',
             'custody: CUSTODY-UNKNOWN — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer '
             'UNKNOWN: reachable production consumer + per-invocation receipt incl denials not established in bound '
             'source (no firing); prerequisite land wiring patch or reachability test proving consumer, or exact '
             'blocker above clears first',
             'CM-001 Rust implementation (local)',
             'GEN-C3-R095',
             'CUSTODY-UNKNOWN',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R096': ['UNKNOWN',
             'integrated-blocker-receipt',
             'wave8-custody/cm/lucidota-cm-runtime/organelles/cognitive-multiplex.manifest.json',
             'schema_version',
             'custody: CUSTODY-UNKNOWN — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer '
             'UNKNOWN: reachable production consumer + per-invocation receipt incl denials not established in bound '
             'source (no firing); prerequisite land wiring patch or reachability test proving consumer, or exact '
             'blocker above clears first',
             'CM 38 organelles: manifest inventory',
             'GEN-C3-R096',
             'CUSTODY-UNKNOWN',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R097': ['UNKNOWN',
             'integrated-blocker-receipt',
             'capability-registry/src/bin/serve.rs',
             'read_records',
             'custody: CUSTODY-UNKNOWN — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer '
             'UNKNOWN: reachable production consumer + per-invocation receipt incl denials not established in bound '
             'source (no firing); prerequisite land wiring patch or reachability test proving consumer, or exact '
             'blocker above clears first',
             'capreg-serve (Unix socket query surface)',
             'GEN-C3-R097',
             'CUSTODY-UNKNOWN',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R098': ['UNKNOWN',
             'integrated-blocker-receipt',
             'organelles/crates/organelle-host/src/lib.rs',
             'transport_restriction_native_denied_when_not_declared',
             'custody: CUSTODY-UNKNOWN — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer '
             'UNKNOWN: reachable production consumer + per-invocation receipt incl denials not established in bound '
             'source (no firing); prerequisite land wiring patch or reachability test proving consumer, or exact '
             'blocker above clears first',
             'organelle-host live run 2026-10-27',
             'GEN-C3-R098',
             'CUSTODY-UNKNOWN',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R099': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'serving probe requires authorized NIM call (lane forbidden to fire); consumer refs verified offline; '
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'Nvidia NIM chat nvidia/nemotron-3-ultra-550b-a55b',
             'GEN-C3-R099',
             'PROVIDER-MODEL',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R100': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'serving probe requires authorized NIM call (lane forbidden to fire); consumer refs verified offline; '
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'Nvidia NIM chat nvidia/nemotron-3.5-lightning-30b-a3b',
             'GEN-C3-R100',
             'PROVIDER-MODEL',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R101': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'authorized NIM serving probe + served-model attestation for this model (no firing in this lane); '
             'listing/consumer refs verified offline, listing != serving; wire-consumer UNKNOWN: reachable production '
             'consumer + per-invocation receipt incl denials not established in bound source (no firing); prerequisite '
             'land wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'Nvidia NIM chat nvidia/nemotron-3.5-bolt-e4b',
             'GEN-C3-R101',
             'PROVIDER-MODEL',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R102': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'authorized NIM serving probe + served-model attestation for this model (no firing in this lane); '
             'listing/consumer refs verified offline, listing != serving; wire-consumer UNKNOWN: reachable production '
             'consumer + per-invocation receipt incl denials not established in bound source (no firing); prerequisite '
             'land wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'Nvidia NIM chat poolside/laguna-xs-2.1',
             'GEN-C3-R102',
             'PROVIDER-MODEL',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R103': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'exact prerequisite: authorized NIM serving probe + served-model attestation for nano-omni (firing lane '
             'owns, this lane no firing); true P203; wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'Nvidia NIM chat nvidia/nemotron-3-nano-omni-30b-a3b-reasoning',
             'GEN-C3-R103',
             'PROVIDER-MODEL',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R104': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'exact prerequisite: authorized NIM serving probe + served-model attestation for super-vl-120b (firing '
             'lane owns); true P204; C1 slot reuses C2 adjudication 08a5216; wire-consumer UNKNOWN: reachable '
             'production consumer + per-invocation receipt incl denials not established in bound source (no firing); '
             'prerequisite land wiring patch or reachability test proving consumer, or exact blocker above clears '
             'first',
             'Nvidia NIM chat nvidia/nemotron-3.5-super-vl-120b-a12b',
             'GEN-C3-R104',
             'PROVIDER-MODEL',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R105': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'authorized NIM serving probe + served-model attestation for this model (no firing in this lane); '
             'listing/consumer refs verified offline, listing != serving; content registry_id '
             'nvidia-nim-chat-gemma-4-31b-it mismatches calls/prompt nvidia-nim-chat-gemma-4-31b (pinned in probe); '
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'Nvidia NIM chat google/gemma-4-31b-it',
             'GEN-C3-R105',
             'PROVIDER-MODEL',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R106': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'authorized NIM serving probe + served-model attestation for this model (no firing in this lane); '
             'listing/consumer refs verified offline, listing != serving; wire-consumer UNKNOWN: reachable production '
             'consumer + per-invocation receipt incl denials not established in bound source (no firing); prerequisite '
             'land wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'Nvidia NIM chat meta/muse-glimmer-30b',
             'GEN-C3-R106',
             'PROVIDER-MODEL',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R107': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'exact prerequisite: authorized NIM serving probe + served-model attestation for glm-5.3-flash (firing '
             'lane owns, this lane no firing); true P207; wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'Nvidia NIM chat z-ai/glm-5.3-flash',
             'GEN-C3-R107',
             'PROVIDER-MODEL',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R108': ['UNKNOWN',
             'integrated-blocker-receipt',
             'custom-connectors/custom.legacy-cloudflare/CONNECTOR.md',
             'Cloudflare',
             'RETIRED v1 agent in little-people/v1-rejected; exact prerequisite to reopen = Zack un-retire decision; '
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'ATLAS v1 agent RETIRED',
             'GEN-C3-R108',
             'CONNECTOR',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R109': ['UNKNOWN',
             'integrated-blocker-receipt',
             'custom-connectors/custom.legacy-cloudflare/CONNECTOR.md',
             'Cloudflare',
             'RETIRED v1 agent in little-people/v1-rejected; exact prerequisite to reopen = Zack un-retire decision; '
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'BEACON v1 agent RETIRED',
             'GEN-C3-R109',
             'CONNECTOR',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R110': ['UNKNOWN',
             'integrated-blocker-receipt',
             'custom-connectors/custom.legacy-cloudflare/CONNECTOR.md',
             'Cloudflare',
             'RETIRED v1 agent in little-people/v1-rejected; exact prerequisite to reopen = Zack un-retire decision; '
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'CINDER v1 agent RETIRED',
             'GEN-C3-R110',
             'CONNECTOR',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R111': ['UNKNOWN',
             'integrated-blocker-receipt',
             'custom-connectors/custom.legacy-cloudflare/CONNECTOR.md',
             'Cloudflare',
             'RETIRED v1 DUNE: exact prerequisite to reopen = Zack un-retire decision; true P135; wire-consumer '
             'UNKNOWN: reachable production consumer + per-invocation receipt incl denials not established in bound '
             'source (no firing); prerequisite land wiring patch or reachability test proving consumer, or exact '
             'blocker above clears first',
             'DUNE v1 agent RETIRED',
             'GEN-C3-R111',
             'CONNECTOR',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R112': ['UNKNOWN',
             'integrated-blocker-receipt',
             'custom-connectors/custom.legacy-cloudflare/CONNECTOR.md',
             'Cloudflare',
             'RETIRED v1 agent in little-people/v1-rejected; exact prerequisite to reopen = Zack un-retire decision; '
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'FABLE v1 agent RETIRED',
             'GEN-C3-R112',
             'CONNECTOR',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R113': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R113',
             'custody: EXTERNAL-NO-LOCAL-SOURCE — integration = recovery+hash-pin or blocker/retire receipt; '
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'EMBER v1 daemon RETIRED',
             'GEN-C3-R113',
             'EXTERNAL-NO-LOCAL-SOURCE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R114': ['UNKNOWN',
             'integrated-blocker-receipt',
             'custom-connectors/custom.legacy-cloudflare/CONNECTOR.md',
             'Cloudflare',
             'live connector status probe outside lane authorization + production consumer wiring; connector '
             'custody/docs offline only; wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt '
             'incl denials not established in bound source (no firing); prerequisite land wiring patch or reachability '
             'test proving consumer, or exact blocker above clears first',
             'GATE gateway agent v2',
             'GEN-C3-R114',
             'CONNECTOR',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R115': ['UNKNOWN',
             'integrated-blocker-receipt',
             'apploop-wiring/keeper/config.json',
             'command_argv',
             'custody: TOKEN-DIR — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer UNKNOWN: '
             'reachable production consumer + per-invocation receipt incl denials not established in bound source (no '
             'firing); prerequisite land wiring patch or reachability test proving consumer, or exact blocker above '
             'clears first',
             'KEEPER local-ops agent v2',
             'GEN-C3-R115',
             'TOKEN-DIR',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R116': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R116',
             'custody: EXTERNAL-NO-LOCAL-SOURCE — integration = recovery+hash-pin or blocker/retire receipt; '
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'SCOUT recon agent v2',
             'GEN-C3-R116',
             'EXTERNAL-NO-LOCAL-SOURCE',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R117': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R117',
             'custody: EXTERNAL-NO-LOCAL-SOURCE — integration = recovery+hash-pin or blocker/retire receipt; '
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'HERALD comms agent v2',
             'GEN-C3-R117',
             'EXTERNAL-NO-LOCAL-SOURCE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R118': ['UNKNOWN',
             'integrated-blocker-receipt',
             'black-box/forge/page-ledger/page_ledger.rs',
             'Deterministic',
             'custody: TOKEN-DIR — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer UNKNOWN: '
             'reachable production consumer + per-invocation receipt incl denials not established in bound source (no '
             'firing); prerequisite land wiring patch or reachability test proving consumer, or exact blocker above '
             'clears first',
             'FORGE builder agent v2',
             'GEN-C3-R118',
             'TOKEN-DIR',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R119': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R119',
             'custody: EXTERNAL-NO-LOCAL-SOURCE — integration = recovery+hash-pin or blocker/retire receipt; '
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'TIDE watcher agent v2',
             'GEN-C3-R119',
             'EXTERNAL-NO-LOCAL-SOURCE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R120': ['UNKNOWN',
             'integrated-blocker-receipt',
             'palantour-read/pt-oracle-audit/lanes/lane-d/pt-oracle/src/lib.rs',
             'test_byte_span_out_of_bounds',
             'custody: TOKEN-DIR — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer UNKNOWN: '
             'reachable production consumer + per-invocation receipt incl denials not established in bound source (no '
             'firing); prerequisite land wiring patch or reachability test proving consumer, or exact blocker above '
             'clears first',
             'PALANTOUR repomix pack (Oct 6 recovery)',
             'GEN-C3-R120',
             'TOKEN-DIR',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R121': ['UNKNOWN',
             'integrated-blocker-receipt',
             'wreck/wreck-canon/src/lib.rs',
             'policy_derives_from_canon',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'Wreck deterministic change governor (live repo)',
             'GEN-C3-R121',
             'OWNER-ROOT',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R122': ['UNKNOWN',
             'integrated-blocker-receipt',
             'palantour-read/pt-oracle-audit/lanes/lane-d/pt-oracle/src/lib.rs',
             'test_byte_span_out_of_bounds',
             'custody: TOKEN-DIR — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer UNKNOWN: '
             'reachable production consumer + per-invocation receipt incl denials not established in bound source (no '
             'firing); prerequisite land wiring patch or reachability test proving consumer, or exact blocker above '
             'clears first',
             'PALANTOUR crates restored live (gis)',
             'GEN-C3-R122',
             'TOKEN-DIR',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R123': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-core/src/lib.rs',
             'hash_bytes',
             'custody: CUSTODY-UNKNOWN — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer '
             'UNKNOWN: reachable production consumer + per-invocation receipt incl denials not established in bound '
             'source (no firing); prerequisite land wiring patch or reachability test proving consumer, or exact '
             'blocker above clears first',
             'pt-core blake2b CAS + receipts + ternary kernel',
             'GEN-C3-R123',
             'CUSTODY-UNKNOWN',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R124': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-ledger/src/lib.rs',
             'checkpoint_tamper_detected',
             'custody: CUSTODY-UNKNOWN — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer '
             'UNKNOWN: reachable production consumer + per-invocation receipt incl denials not established in bound '
             'source (no firing); prerequisite land wiring patch or reachability test proving consumer, or exact '
             'blocker above clears first',
             'pt-ledger append-only hash-linked signed ledger',
             'GEN-C3-R124',
             'CUSTODY-UNKNOWN',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R125': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-absurd/src/lib.rs',
             'test_dedup_key_content_addressed',
             'custody: CUSTODY-UNKNOWN — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer '
             'UNKNOWN: reachable production consumer + per-invocation receipt incl denials not established in bound '
             'source (no firing); prerequisite land wiring patch or reachability test proving consumer, or exact '
             'blocker above clears first',
             'pt-absurd durable DAG executor (Snowball queue)',
             'GEN-C3-R125',
             'CUSTODY-UNKNOWN',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R126': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-oracle/src/lib.rs',
             'test_byte_span_out_of_bounds',
             'custody: TOKEN-DIR — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer UNKNOWN: '
             'reachable production consumer + per-invocation receipt incl denials not established in bound source (no '
             'firing); prerequisite land wiring patch or reachability test proving consumer, or exact blocker above '
             'clears first',
             'pt-oracle evidence gating (candidate to proven)',
             'GEN-C3-R126',
             'TOKEN-DIR',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R127': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-percyphon/src/lib.rs',
             'deterministic',
             'custody: CUSTODY-UNKNOWN — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer '
             'UNKNOWN: reachable production consumer + per-invocation receipt incl denials not established in bound '
             'source (no firing); prerequisite land wiring patch or reachability test proving consumer, or exact '
             'blocker above clears first',
             'pt-percyphon deterministic identity engine',
             'GEN-C3-R127',
             'CUSTODY-UNKNOWN',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R128': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-decent/src/lib.rs',
             'test_verify_rejects_bad_sig',
             'custody: CUSTODY-UNKNOWN — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer '
             'UNKNOWN: reachable production consumer + per-invocation receipt incl denials not established in bound '
             'source (no firing); prerequisite land wiring patch or reachability test proving consumer, or exact '
             'blocker above clears first',
             'pt-decent DeCENT JNI crypto core',
             'GEN-C3-R128',
             'CUSTODY-UNKNOWN',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R129': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-coin/src/lib.rs',
             'aggregated_range_proof_rejects_tampered_commitment',
             'custody: CUSTODY-UNKNOWN — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer '
             'UNKNOWN: reachable production consumer + per-invocation receipt incl denials not established in bound '
             'source (no firing); prerequisite land wiring patch or reachability test proving consumer, or exact '
             'blocker above clears first',
             'pt-coin CLSAG ring-signature coin',
             'GEN-C3-R129',
             'CUSTODY-UNKNOWN',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R130': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-semantic/src/lib.rs',
             'COLLECTED_RESEARCH',
             'custody: CUSTODY-UNKNOWN — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer '
             'UNKNOWN: reachable production consumer + per-invocation receipt incl denials not established in bound '
             'source (no firing); prerequisite land wiring patch or reachability test proving consumer, or exact '
             'blocker above clears first',
             'pt-semantic SemanticBox encoder/decoder + oracle gate',
             'GEN-C3-R130',
             'CUSTODY-UNKNOWN',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R131': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-ghost/src/lib.rs',
             'construction',
             'custody: CUSTODY-UNKNOWN — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer '
             'UNKNOWN: reachable production consumer + per-invocation receipt incl denials not established in bound '
             'source (no firing); prerequisite land wiring patch or reachability test proving consumer, or exact '
             'blocker above clears first',
             'pt-ghost agent (JA3, mail_tm, impersonate, credentials)',
             'GEN-C3-R131',
             'CUSTODY-UNKNOWN',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R132': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-mcp/src/lib.rs',
             'is_expired',
             'custody: CUSTODY-UNKNOWN — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer '
             'UNKNOWN: reachable production consumer + per-invocation receipt incl denials not established in bound '
             'source (no firing); prerequisite land wiring patch or reachability test proving consumer, or exact '
             'blocker above clears first',
             'pt-mcp MCP tool registry + canvas + sessions',
             'GEN-C3-R132',
             'CUSTODY-UNKNOWN',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R133': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-council/src/lib.rs',
             'approval_threshold_math',
             'custody: CUSTODY-UNKNOWN — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer '
             'UNKNOWN: reachable production consumer + per-invocation receipt incl denials not established in bound '
             'source (no firing); prerequisite land wiring patch or reachability test proving consumer, or exact '
             'blocker above clears first',
             'pt-council verdict machinery',
             'GEN-C3-R133',
             'CUSTODY-UNKNOWN',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R134': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-db/src/lib.rs',
             'atomic_consensus_update',
             'custody: CUSTODY-UNKNOWN — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer '
             'UNKNOWN: reachable production consumer + per-invocation receipt incl denials not established in bound '
             'source (no firing); prerequisite land wiring patch or reachability test proving consumer, or exact '
             'blocker above clears first',
             'pt-db database layer (SurrealDB + redb + memmap2)',
             'GEN-C3-R134',
             'CUSTODY-UNKNOWN',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R135': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-reticulum/src/lib.rs',
             'test_announce_invalid_key_length',
             'custody: CUSTODY-UNKNOWN — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer '
             'UNKNOWN: reachable production consumer + per-invocation receipt incl denials not established in bound '
             'source (no firing); prerequisite land wiring patch or reachability test proving consumer, or exact '
             'blocker above clears first',
             'pt-reticulum minimal RNS client',
             'GEN-C3-R135',
             'CUSTODY-UNKNOWN',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R136': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-truecrypto/SPEC.md',
             'TrueCrypto — 3×3 Ternary Cryptographic Cube (SPEC)',
             'custody: CUSTODY-UNKNOWN — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer '
             'UNKNOWN: reachable production consumer + per-invocation receipt incl denials not established in bound '
             'source (no firing); prerequisite land wiring patch or reachability test proving consumer, or exact '
             'blocker above clears first',
             'pt-truecrypto (12 sub-crates, 2nd-largest crate dir)',
             'GEN-C3-R136',
             'CUSTODY-UNKNOWN',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R137': ['UNKNOWN',
             'integrated-blocker-receipt',
             'longtail/mine/cl0wnCar69_p1nkSoC/DeCENT_CHAMELEON_PERCYPHON.md',
             'BEAT 3 — THE CHAMELEON NODE: DeCENT × Percyphon × Reticulum',
             'custody: CUSTODY-UNKNOWN — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer '
             'UNKNOWN: reachable production consumer + per-invocation receipt incl denials not established in bound '
             'source (no firing); prerequisite land wiring patch or reachability test proving consumer, or exact '
             'blocker above clears first',
             'cl0wnCar69_p1nkSoC Android on-device LLM app',
             'GEN-C3-R137',
             'CUSTODY-UNKNOWN',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R138': ['UNKNOWN',
             'integrated-blocker-receipt',
             'palantour-read/pt-oracle-audit/lanes/lane-d/pt-oracle/src/lib.rs',
             'test_byte_span_out_of_bounds',
             'custody: TOKEN-DIR — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer UNKNOWN: '
             'reachable production consumer + per-invocation receipt incl denials not established in bound source (no '
             'firing); prerequisite land wiring patch or reachability test proving consumer, or exact blocker above '
             'clears first',
             'PALANTOUR scaffold crates (named as if built)',
             'GEN-C3-R138',
             'TOKEN-DIR',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R139': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; '
             'matrix+register refs verified, listing != serving; wire-consumer UNKNOWN: reachable production consumer '
             '+ per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'Exchange key: NVIDIA NIM',
             'GEN-C3-R139',
             'EXCHANGE-ROUTE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R140': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; '
             'matrix+register refs verified, listing != serving; wire-consumer UNKNOWN: reachable production consumer '
             '+ per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'Exchange key: DeepSeek',
             'GEN-C3-R140',
             'EXCHANGE-ROUTE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R141': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; '
             'matrix+register refs verified, listing != serving; wire-consumer UNKNOWN: reachable production consumer '
             '+ per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'Exchange key: Groq',
             'GEN-C3-R141',
             'EXCHANGE-ROUTE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R142': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; '
             'matrix+register refs verified, listing != serving; wire-consumer UNKNOWN: reachable production consumer '
             '+ per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'Exchange key: Cerebras',
             'GEN-C3-R142',
             'EXCHANGE-ROUTE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R143': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; '
             'matrix+register refs verified, listing != serving; wire-consumer UNKNOWN: reachable production consumer '
             '+ per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'Exchange key: Mistral',
             'GEN-C3-R143',
             'EXCHANGE-ROUTE',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R144': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; '
             'matrix+register refs verified, listing != serving; wire-consumer UNKNOWN: reachable production consumer '
             '+ per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'Exchange key: Cohere',
             'GEN-C3-R144',
             'EXCHANGE-ROUTE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R145': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; '
             'matrix+register refs verified, listing != serving; wire-consumer UNKNOWN: reachable production consumer '
             '+ per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'Exchange key: OpenRouter',
             'GEN-C3-R145',
             'EXCHANGE-ROUTE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R146': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; '
             'matrix+register refs verified, listing != serving; wire-consumer UNKNOWN: reachable production consumer '
             '+ per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'Exchange key: ai-router (failover pool)',
             'GEN-C3-R146',
             'EXCHANGE-ROUTE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R147': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; '
             'matrix+register refs verified, listing != serving; wire-consumer UNKNOWN: reachable production consumer '
             '+ per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'Exchange key: Cloudflare Workers AI (via lucidota-ai proxy)',
             'GEN-C3-R147',
             'EXCHANGE-ROUTE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R148': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; '
             'matrix+register refs verified, listing != serving; wire-consumer UNKNOWN: reachable production consumer '
             '+ per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'Exchange key: Friendli',
             'GEN-C3-R148',
             'EXCHANGE-ROUTE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R149': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; '
             'matrix+register refs verified, listing != serving; wire-consumer UNKNOWN: reachable production consumer '
             '+ per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'Exchange key: Zen / OpenCode',
             'GEN-C3-R149',
             'EXCHANGE-ROUTE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R150': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'RETIRE tombstone gpt-oss-20b EOL in worker.js; prerequisite to reopen: newer verified evidence + '
             'Zack-approved lifecycle transition; wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'Nvidia NIM chat openai/gpt-oss-20b (DEAD 2026-11-21)',
             'GEN-C3-R150',
             'PROVIDER-MODEL',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R151': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'authorized serving probe + served-model attestation (no firing in this lane); exact model in '
             'matrix+register verified, listing != serving; wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'Exchange proven: NIM google/gemma-4-31b-it (inference)',
             'GEN-C3-R151',
             'EXCHANGE-ROUTE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R152': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'authorized serving probe + served-model attestation (no firing in this lane); exact model in '
             'matrix+register verified, listing != serving; wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'Exchange proven: Groq qwen/qwen3.8-27b (inference)',
             'GEN-C3-R152',
             'EXCHANGE-ROUTE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R153': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'authorized serving probe + served-model attestation (no firing in this lane); exact model in '
             'matrix+register verified, listing != serving; wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'Exchange proven: Cerebras qwen-3.8-27b (inference)',
             'GEN-C3-R153',
             'EXCHANGE-ROUTE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R154': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'authorized serving probe + served-model attestation (no firing in this lane); exact model in '
             'matrix+register verified, listing != serving; wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'Exchange proven: Mistral ministral-14b-latest (inference)',
             'GEN-C3-R154',
             'EXCHANGE-ROUTE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R155': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/docs/provider-matrix-w5.csv',
             'command-r7b-12-2024',
             'authorized serving probe + served-model attestation (no firing in this lane); exact model in '
             'matrix+register verified, listing != serving; wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'Exchange proven: Cohere command-r7b-12-2024 (inference)',
             'GEN-C3-R155',
             'EXCHANGE-ROUTE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R156': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/docs/provider-matrix-w5.csv',
             '@cf/google/gemma-4-26b-a4b-it',
             'authorized serving probe + served-model attestation (no firing in this lane); exact model in '
             'matrix+register verified, listing != serving; candidate_patch corrupt/fragment as supplied (git apply '
             '--check fails), pinned unapplied; wire-consumer UNKNOWN: reachable production consumer + per-invocation '
             'receipt incl denials not established in bound source (no firing); prerequisite land wiring patch or '
             'reachability test proving consumer, or exact blocker above clears first',
             'Exchange proven: Cloudflare @cf/google/gemma-4-26b-a4b-it (inference)',
             'GEN-C3-R156',
             'EXCHANGE-ROUTE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R157': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/docs/provider-matrix-w5.csv',
             'nvidia/nemotron-3-embed-1b',
             'authorized serving probe + served-model attestation (no firing in this lane); exact model in '
             'matrix+register verified, listing != serving; wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'Exchange proven: NIM nvidia/nemotron-3-embed-1b (embedding, 2048 dims)',
             'GEN-C3-R157',
             'EXCHANGE-ROUTE',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R158': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/docs/provider-matrix-w5.csv',
             '@cf/baai/bge-base-en-v1.5',
             'authorized serving probe + served-model attestation (no firing in this lane); exact model in '
             'matrix+register verified, listing != serving; wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'Exchange proven: Cloudflare @cf/baai/bge-base-en-v1.5 (embedding, 768 dims)',
             'GEN-C3-R158',
             'EXCHANGE-ROUTE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R159': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/docs/provider-matrix-w5.csv',
             'ai-router',
             'authorized serving probe + served-model attestation (no firing in this lane); exact model in '
             'matrix+register verified, listing != serving; wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'Exchange proven: ai-router failover pool (unpinned inference only)',
             'GEN-C3-R159',
             'EXCHANGE-ROUTE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R160': ['UNKNOWN',
             'integrated-blocker-receipt',
             'exchange/worker.js',
             'pruneHealthObservations',
             'authorized serving probe + served-model attestation (no firing in this lane); matrix+register verified; '
             'content registry_id mismatches calls.csv (pinned); wire-consumer UNKNOWN: reachable production consumer '
             '+ per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'Exchange proven: OpenRouter baidu/ernie-5.5-flash-preview:free (inference)',
             'GEN-C3-R160',
             'EXCHANGE-ROUTE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R161': ['UNKNOWN',
             'integrated-blocker-receipt',
             'indy-reads/src/lib.rs',
             'vcs_clean',
             'custody: TOKEN-DIR — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer UNKNOWN: '
             'reachable production consumer + per-invocation receipt incl denials not established in bound source (no '
             'firing); prerequisite land wiring patch or reachability test proving consumer, or exact blocker above '
             'clears first',
             'Indy polycareer treelite routing gate (candidate organelle)',
             'GEN-C3-R161',
             'TOKEN-DIR',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R162': ['UNKNOWN',
             'integrated-blocker-receipt',
             'indy-reads/src/lib.rs',
             'vcs_clean',
             'custody: TOKEN-DIR — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer UNKNOWN: '
             'reachable production consumer + per-invocation receipt incl denials not established in bound source (no '
             'firing); prerequisite land wiring patch or reachability test proving consumer, or exact blocker above '
             'clears first',
             'Indy polycareer role-router (candidate organelle)',
             'GEN-C3-R162',
             'TOKEN-DIR',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R163': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R163',
             'custody: TOKEN-DIR — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer UNKNOWN: '
             'reachable production consumer + per-invocation receipt incl denials not established in bound source (no '
             'firing); prerequisite land wiring patch or reachability test proving consumer, or exact blocker above '
             'clears first',
             'soleita organelle (codon so)',
             'GEN-C3-R163',
             'TOKEN-DIR',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R164': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-send/wo-200/wo031-fixture/src/main.rs',
             'landlock_abi_version',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'Landlock self-restriction fixture harness (WO-031)',
             'GEN-C3-R164',
             'PATH-RESOLVED',
             True,
             'full-send/wo-200/wo031-fixture/src/main.rs'],
 'C3-R165': ['UNKNOWN',
             'integrated-blocker-receipt',
             'filtertest/src/main.rs',
             'SeccompAction',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'seccomp self-test filter binary (filtertest)',
             'GEN-C3-R165',
             'PATH-RESOLVED',
             False,
             'filtertest/src/main.rs'],
 'C3-R166': ['UNKNOWN',
             'integrated-blocker-receipt',
             'pouw-mesh/rs/src/property.rs',
             'merkle_proofs_reject_tampering',
             'git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, '
             'acceptance UNKNOWN); wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl '
             'denials not established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer, or exact blocker above clears first',
             'Property-based invariant tests (pouw-mesh)',
             'GEN-C3-R166',
             'PATH-RESOLVED',
             True,
             'pouw-mesh/rs/src/property.rs'],
 'C3-R167': ['UNKNOWN',
             'integrated-blocker-receipt',
             'rust-audit/rs/src/bin/enrich-graphs-rs.rs',
             'merge_nodes_never_regresses_status',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'Dev-graph enrichment + master graph builder (enrich-graphs-rs)',
             'GEN-C3-R167',
             'PATH-RESOLVED',
             True,
             'rust-audit/rs/src/bin/enrich-graphs-rs.rs'],
 'C3-R168': ['UNKNOWN',
             'integrated-blocker-receipt',
             'panopticon/round3-scratch/subcanopy-guard/src/subcanopy_guard/normalize.py',
             '_classify_base64_encoding',
             'Zack licence/adoption decision for foreign vendored AGPL-3.0 subcanopy-guard; do not vendor-merge; '
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'Indirect prompt-injection scanner (Subcanopy Guard) — FOREIGN, AGPL-3.0',
             'GEN-C3-R168',
             'PATH-RESOLVED',
             False,
             'panopticon/round3-scratch/subcanopy-guard/src/subcanopy_guard/scanner.py'],
 'C3-R169': ['UNKNOWN',
             'integrated-blocker-receipt',
             'panopticon/round12-append.py',
             '---- DEFS: (slug, repo, sev, header, register-body-markdown) ----',
             'git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, '
             'acceptance UNKNOWN); wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl '
             'denials not established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer, or exact blocker above clears first',
             'Panopticon defect-graph ingest (round12-append)',
             'GEN-C3-R169',
             'PATH-RESOLVED',
             True,
             'panopticon/round12-append.py'],
 'C3-R170': ['UNKNOWN',
             'integrated-blocker-receipt',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-core/src/policy.rs',
             'eviction_removes_oldest_lowest_priority',
             'Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs '
             'OPERATION-LOUISIANA) + git custody landing; wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'ready_queue',
             'GEN-C3-R170',
             'PATH-RESOLVED',
             True,
             'louisiana-staging-merge/crates/luci2ota-core/src/policy.rs'],
 'C3-R171': ['UNKNOWN',
             'integrated-blocker-receipt',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer2/tests/workflow2.rs',
             'check11_predicate_on_unknown_port_rejected',
             'Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs '
             'OPERATION-LOUISIANA) + git custody landing; wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'workflow_spec_v2_typed_port_graph_validation',
             'GEN-C3-R171',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R172': ['UNKNOWN',
             'integrated-blocker-receipt',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer2/src/workflow.rs',
             'validate_with_policy_record',
             'recover 7 workflow fixture originals (migration tests 1/3, 2 NotFound) + Louisiana merge-target/git '
             'custody decision; wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl '
             'denials not established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer, or exact blocker above clears first',
             'workflow_spec_v1_and_v1_to_v2_conversion',
             'GEN-C3-R172',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R173': ['UNKNOWN',
             'integrated-blocker-receipt',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer2/src/lib.rs',
             'provenance_graph_rejects_ungrounded_nodes_and_detects_contradictions',
             'operator gate: Zack: key/ontology/personal-data decision — integration = decision packet + independent '
             'work around gate; wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl '
             'denials not established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer, or exact blocker above clears first',
             'ontology_compilation_go50_d25_c25',
             'GEN-C3-R173',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R174': ['UNKNOWN',
             'integrated-blocker-receipt',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer2/src/graph.rs',
             'duplicate_node_rejected_not_overwritten',
             'Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs '
             'OPERATION-LOUISIANA) + git custody landing; wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'provenance_graph',
             'GEN-C3-R174',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R175': ['UNKNOWN',
             'integrated-blocker-receipt',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-runtime/src/tests.rs',
             'ra09_unauthorized_contest_records_nothing',
             'Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs '
             'OPERATION-LOUISIANA) + git custody landing; wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'system1_engine_intake_routing',
             'GEN-C3-R175',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R176': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R176',
             'custody: PATH-UNRESOLVED — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer '
             'UNKNOWN: reachable production consumer + per-invocation receipt incl denials not established in bound '
             'source (no firing); prerequisite land wiring patch or reachability test proving consumer, or exact '
             'blocker above clears first',
             'strategy_registry_and_pagerank_refresh_strategies',
             'GEN-C3-R176',
             'PATH-UNRESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R177': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R177',
             'custody: CUSTODY-MISSING — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer '
             'UNKNOWN: reachable production consumer + per-invocation receipt incl denials not established in bound '
             'source (no firing); prerequisite land wiring patch or reachability test proving consumer, or exact '
             'blocker above clears first',
             'inference_metrics_and_budget_gate',
             'GEN-C3-R177',
             'CUSTODY-MISSING',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R178': ['UNKNOWN',
             'integrated-blocker-receipt',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-runtime/src/memory_adapters.rs',
             'corrupt_for_test',
             'Zack merge-target decision for recovered Louisiana tree + git custody landing; model returned no claims '
             '(CUSTODY_BLOCKED, excerpt-bound); evidence_deref.rs absent from recovered luci2ota-runtime '
             '(memory_adapters present); wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt '
             'incl denials not established in bound source (no firing); prerequisite land wiring patch or reachability '
             'test proving consumer, or exact blocker above clears first',
             'runtime_memory_adapters_and_evidence_deref',
             'GEN-C3-R178',
             'PATH-PARTIAL',
             True,
             'louisiana-staging-merge/crates/luci2ota-runtime/src/memory_adapters.rs'],
 'C3-R179': ['UNKNOWN',
             'integrated-blocker-receipt',
             'aggravated-98-wave2/louisiana-recovered/src/crates/router-empirical/tests/store_tests.rs',
             'missing_observations_are_a_queryable_set_difference',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'empirical_intent_observation_store',
             'GEN-C3-R179',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R181': ['UNKNOWN',
             'integrated-blocker-receipt',
             'aggravated-98-wave2/louisiana-recovered/src/crates/router-core/src/bandit.rs',
             'cooling_arm_loses_to_eligible_but_is_never_excluded',
             'recover + hash-pin canonical owner source tree (top-level absent bounded; recovered copies identity '
             'unadjudicated) + Louisiana merge decision; wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'router_core_decision_engine',
             'GEN-C3-R181',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R182': ['UNKNOWN',
             'integrated-blocker-receipt',
             'aggravated-98-wave2/louisiana-recovered/src/crates/router-capindex/src/lib.rs',
             'sql_candidates_by_tag',
             'recover + hash-pin canonical owner source tree (top-level absent bounded; recovered copies identity '
             'unadjudicated) + Louisiana merge decision; wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'capability_index_retrieval',
             'GEN-C3-R182',
             'PATH-RESOLVED',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R183': ['UNKNOWN',
             'integrated-blocker-receipt',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R183',
             'custody: PATH-UNRESOLVED — integration = recovery+hash-pin or blocker/retire receipt; wire-consumer '
             'UNKNOWN: reachable production consumer + per-invocation receipt incl denials not established in bound '
             'source (no firing); prerequisite land wiring patch or reachability test proving consumer, or exact '
             'blocker above clears first',
             'composition_and_strategy_selection',
             'GEN-C3-R183',
             'PATH-UNRESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R184': ['UNKNOWN',
             'integrated-blocker-receipt',
             'babel/src/checker.rs',
             'block_ids',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'babel_metamorphic_verification_gate',
             'GEN-C3-R184',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R185': ['UNKNOWN',
             'integrated-blocker-receipt',
             'aggravated-98-wave2/louisiana-recovered/src/crates/graphapp/src/runtime.rs',
             'apply_mutations_and_rank',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'graphapp_adaptive_runtime_and_actor_engine',
             'GEN-C3-R185',
             'PATH-RESOLVED',
             True,
             'organelles/crates/graphapp/src/engine.rs'],
 'C3-R186': ['UNKNOWN',
             'integrated-blocker-receipt',
             'aggravated-98-wave2/louisiana-recovered/src/crates/graphapp/src/anytime.rs',
             'anytime_landmark_astar_with_scratch',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'graphapp_graph_kernels_focal_anytime_dzig',
             'GEN-C3-R186',
             'PATH-RESOLVED',
             True,
             'organelles/crates/graphapp/src/selfcorrect.rs'],
 'C3-R187': ['UNKNOWN',
             'integrated-blocker-receipt',
             'aggravated-98-wave2/louisiana-recovered/src/crates/graphapp/src/merge.rs',
             'mark_failed',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'graphapp_merge_and_permission_grants',
             'GEN-C3-R187',
             'PATH-RESOLVED',
             True,
             'organelles/crates/graphapp/src/merge.rs'],
 'C3-R188': ['UNKNOWN',
             'integrated-blocker-receipt',
             'aggravated-98-wave2/louisiana-recovered/src/crates/lowland/src/claim.rs',
             'regression_adv_lowland_01_rejects_whitespace_claim_and_empty_pin',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'lowland_boundary_enforcement',
             'GEN-C3-R188',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R189': ['UNKNOWN',
             'integrated-blocker-receipt',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-bin/src/store.rs',
             'ds09_utf8_casefold_snippet_limit_zero_and_token_index_tamper_defense',
             'Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs '
             'OPERATION-LOUISIANA) + git custody landing; wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'luci2ota_bin_encrypted_sqlite_store',
             'GEN-C3-R189',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R190': ['UNKNOWN',
             'integrated-blocker-receipt',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-bin/src/babel_bridge.rs',
             'check_solver_equivariance',
             'Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs '
             'OPERATION-LOUISIANA) + git custody landing; wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'luci2ota_bin_node_server_and_cli',
             'GEN-C3-R190',
             'SNAPSHOT-SOURCE',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R191': ['UNKNOWN',
             'integrated-blocker-receipt',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-core/src/canon.rs',
             'write_canonical_value',
             'Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs '
             'OPERATION-LOUISIANA) + git custody landing; wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'core_primitives_evidence_hlc_lifecycle_working_set',
             'GEN-C3-R191',
             'PATH-RESOLVED',
             True,
             'louisiana-staging-merge/crates/luci2ota-core/src/evidence.rs'],
 'C3-R192': ['UNKNOWN',
             'integrated-blocker-receipt',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-forge/src/recommend.rs',
             'recommend_node_profile',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'forge_deployment_recommendation',
             'GEN-C3-R192',
             'SNAPSHOT-SOURCE-PIN-MATCH',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R193': ['UNKNOWN',
             'integrated-blocker-receipt',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer3/src/lib.rs',
             'capability_lease_enforces_scope_expiry_tamper_and_revocation',
             'custody: source only in aggravated-98-wave2/louisiana-recovered (not git); layer3 lib tests verified 6/6 '
             '2026-12-24; prerequisite: canonical tree + git custody decision; wire-consumer UNKNOWN: reachable '
             'production consumer + per-invocation receipt incl denials not established in bound source (no firing); '
             'prerequisite land wiring patch or reachability test proving consumer, or exact blocker above clears '
             'first',
             'layer3_default_deny_and_capability_lease_broker',
             'GEN-C3-R193',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R194': ['UNKNOWN',
             'integrated-blocker-receipt',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer4/src/lib.rs',
             'docforge_separates_human_and_machine_recall_and_fails_on_dangling_xref',
             'Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs '
             'OPERATION-LOUISIANA) + git custody landing; wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'docforge_manual_compilation',
             'GEN-C3-R194',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R195': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-send/wo-screenshot/README.md',
             'WO-SCREENSHOT — Perception-verification two-step for screenshot lanes',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'chimney-etl staged ETL pipeline (extract→parse→stage→embed→graph→retrieve over corpus inputs, 15 '
             'etl-wire assembly phases)',
             'GEN-C3-R195',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R196': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-send/projects/krampus-chimney/chimney-etl/organelle-core-adapter/src/lib.rs',
             'adapter_rejects_wrong_typed_fanout_output',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'etl-exchange: source-event identity / exchange format for ETL records',
             'GEN-C3-R196',
             'PATH-RESOLVED',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R197': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-send/projects/krampus-chimney/chimney-etl/etl-retrieve/src/cli.rs',
             'usage_error',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'etl-retrieve: retrieval over the ETL graph/FTS store',
             'GEN-C3-R197',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R198': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-send/projects/krampus-chimney/chimney-etl/etl-lint/src/lib.rs',
             'unknown_key_rejected_in_each_section_and_top_level',
             'true P198=Row90 NIM other ids, registry listing!=serving; seed permutation corrected, adjudicated TRUE '
             'row; exact prerequisite: authorized live serving probe (firing lane, no firing here); canonical round2 '
             'C1-R198 still firing-lane; wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt '
             'incl denials not established in bound source (no firing); prerequisite land wiring patch or reachability '
             'test proving consumer, or exact blocker above clears first',
             'etl-guard / etl-lint / etl-scrub / etl-custody / etl-lineage / etl-monitor / etl-digest / etl-schema: '
             'pipeline governance stages (validation, linting, scrubbing, custody chain, lineage, monitoring, digest, '
             'schema)',
             'GEN-C3-R198',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R199': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-send/projects/krampus-chimney/chimney-etl/cf-embed/src/main.rs',
             'implementation',
             'authorized live embed serving probe for cf-embed/nv-embed/fb-embed + lane-equivalence acceptance (no '
             'firing in this lane); source present in krampus-chimney git, interchangeability DISPROVEN on supplied '
             'snippets, listing != serving; wire-consumer UNKNOWN: reachable production consumer + per-invocation '
             'receipt incl denials not established in bound source (no firing); prerequisite land wiring patch or '
             'reachability test proving consumer, or exact blocker above clears first',
             'etl-embed family: three interchangeable embedding lanes (cf-embed Cloudflare, nv-embed NVIDIA, fb-embed '
             'fallback) + merge-embeddings + etl-load-embeddings (arrow rows)',
             'GEN-C3-R199',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R200': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-send/projects/krampus-chimney/chimney-etl/etl-arrow/src/lib.rs',
             'etl_arrow_error_suggestion_present',
             'true P200=Row100 NIM nemotron-3.5-lightning in registry, serving UNKNOWN; seed permutation corrected, '
             'adjudicated TRUE row; exact prerequisite: authorized live serving probe (firing lane, no firing here); '
             'canonical round2 C1-R200 still firing-lane; wire-consumer UNKNOWN: reachable production consumer + '
             'per-invocation receipt incl denials not established in bound source (no firing); prerequisite land '
             'wiring patch or reachability test proving consumer, or exact blocker above clears first',
             'etl-duck / etl-arrow / etl-graph / etl-er / etl-epic / etl-native / etl-bounded-io / etl-harness / '
             'etl-sources: DuckDB export, Arrow conversion, graph build, entity resolution, epic grouping, native '
             'store, bounded IO, test harness, source registry',
             'GEN-C3-R200',
             'PATH-RESOLVED',
             False,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R202': ['UNKNOWN',
             'integrated-blocker-receipt',
             'polymath-factory/work-r1/exchange-rs-probe/exchange-core/tests/envelope_wire_repro.rs',
             'wire_ordered_envelope_verifies',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'exchange-rs-probe: AI-provider adapter probing with claim semantics (which lane claims which provider), '
             'HTTP timeout/status classification, ballot over probe results',
             'GEN-C3-R202',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R203': ['UNKNOWN',
             'integrated-blocker-receipt',
             'polymath-factory/work-r1/organeyes/src/ingest.rs',
             'missing_file_is_e_io',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'organeyes: work-order wave dispatcher gated on verified receipts + prerequisites (file/state based, no '
             'lease)',
             'GEN-C3-R203',
             'PATH-RESOLVED',
             False,
             'polymath-factory/work-r1/organeyes/dispatch.py'],
 'C3-R204': ['UNKNOWN',
             'integrated-blocker-receipt',
             'polymath-factory/work-r1/organeyes-oneshot/src/main.rs',
             'exit_code_contract_documented',
             'wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl denials not '
             'established in bound source (no firing); prerequisite land wiring patch or reachability test proving '
             'consumer, or exact blocker above clears first',
             'organeyes analytics (oneshot): graph leverage analysis - betweenness, articulation points, layer SPOF, '
             'blast radius, leverage chains, with ternary verdict discipline (unverified edge => leverage UNKNOWN, not '
             'sourced)',
             'GEN-C3-R204',
             'PATH-RESOLVED',
             True,
             '(no resolved local source; custody/context only — do not invent file contents)'],
 'C3-R205': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-throttle/ontology/slot4-contracts/validate.py',
             'check_reservation_exactly_one_target_and_holder',
             'operator gate: Zack: key/ontology/personal-data decision — integration = decision packet + independent '
             'work around gate; wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl '
             'denials not established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer, or exact blocker above clears first',
             'GO ontology contract validator, dual implementation: Python oracle (slot4-contracts/validate.py) and '
             'Rust port (validator-rs) with JCS canonical JSON + sha256',
             'GEN-C3-R205',
             'PATH-PARTIAL',
             False,
             'full-throttle/ontology/slot4-contracts/validate.py'],
 'C3-R206': ['UNKNOWN',
             'integrated-blocker-receipt',
             'full-throttle/recursive-repr/src/store.rs',
             'unknown_graph_rejected',
             'git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, '
             'acceptance UNKNOWN); wire-consumer UNKNOWN: reachable production consumer + per-invocation receipt incl '
             'denials not established in bound source (no firing); prerequisite land wiring patch or reachability test '
             'proving consumer, or exact blocker above clears first',
             'recursive-repr: canonical recursive graph representation - MicroGraph with deterministic content id over '
             'atoms/patterns/opaque nodes',
             'GEN-C3-R206',
             'PATH-RESOLVED',
             True,
             'full-throttle/recursive-repr/src/lib.rs']}

def load():
    led=list(csv.DictReader(open(BASE/"integration-ledger.csv")))
    by={r["call_id"]:r for r in led}
    byrc={(int(r["cycle"]),int(r["row"])):r for r in led}
    gen_q={q["id"]:q for q in map(json.loads,open(BASE/"generated-quarantine/results.jsonl"))}
    gen_p={p["id"]:p for p in map(json.loads,open(BASE/"generated-prompts.jsonl"))}
    gen_i={r["id"]:r for r in csv.DictReader(open(BASE/"generated-index.csv"))}
    return led,by,byrc,gen_q,gen_p,gen_i
def field(prompt,name):
    m=re.search(rf"^- {re.escape(name)}: (.*)$",prompt,re.M)
    return m.group(1) if m else ""
def check(row_override=None,anchor_override=None):
    errs=[];checks=0
    led,by,byrc,gen_q,gen_p,gen_i=load()
    checks+=6
    if len(T)!=140: errs.append(f"table={len(T)} != 140")
    if Counter(v[1] for v in T.values())!=Counter({"integrated":5,"integrated-blocker-receipt":135}):
        errs.append(f"status split {Counter(v[1] for v in T.values())} != 5/135")
    if Counter(v[0] for v in T.values())!=Counter({"DISPROVEN":5,"UNKNOWN":135}):
        errs.append(f"adjudication split {Counter(v[0] for v in T.values())} != 5/135")
    if Counter(v[8] for v in T.values())!=Counter({True:114,False:26}):
        errs.append(f"explicit verdict split {Counter(v[8] for v in T.values())} != 114/26")
    # denominators: quarantine / index / C7 / errors / prior integrated
    checks+=8
    if len(gen_q)!=144 or Counter(q["status"] for q in gen_q.values())!=Counter({"ok":142,"error":2}):
        errs.append(f"quarantine denominator stale: {len(gen_q)} {Counter(q['status'] for q in gen_q.values())}")
    for jid in ("GEN-C3-R201","GEN-C3-R207"):
        if gen_q[jid]["status"]!="error" or gen_q[jid]["usable"]:
            errs.append(f"{jid} error pin stale")
        if by[jid.replace("GEN-","")]["status"] not in ("queued-generated","error-refire"):
            errs.append(f"{jid} ledger status {by[jid.replace('GEN-','')]['status']} unexpected")
    if len(gen_i)!=325 or len(gen_p)!=325:
        errs.append(f"generated index/prompts {len(gen_i)}/{len(gen_p)} != 325")
    not_fired=[k for k in gen_i if k not in gen_q]
    if len(not_fired)!=181 or Counter(gen_i[k]["cycle"] for k in not_fired)!=Counter({"3":55,"7":99,"4":9,"5":9,"6":9}):
        errs.append(f"not-fired denominator stale: {len(not_fired)} {Counter(gen_i[k]['cycle'] for k in not_fired)}")
    c7=[r for r in led if r["cycle"]=="7" and "generated" in r["status"]]
    if len(c7)!=99:
        errs.append(f"C7 generated queued {len(c7)} != 99 (fired/integrated since dispatch? re-adjudicate)")
    for cid in ("C3-R016","C3-R026"):
        if not by[cid]["status"].startswith("integrated"):
            errs.append(f"prior generated {cid} no longer integrated")
    receipts=(W/"compute/lane-c-receipts/RECEIPTS-c3-generated140.md").read_text(errors="ignore")
    for cid,(adj,status,af,anchor,blocker,name,jid,linkage,explicit,source_path) in sorted(T.items()):
        slot=by.get(cid);checks+=1
        if not slot: errs.append(f"{cid} not in ledger");continue
        row=row_override if (row_override and cid==sorted(T)[0]) else int(slot["row"])
        q,p,ix=gen_q.get(jid),gen_p.get(jid),gen_i.get(jid);checks+=1
        if not q or not q["usable"] or q["finish_reason"]!="stop" or q["status"]!="ok":
            errs.append(f"{cid} {jid} not usable/stop in quarantine");continue
        verdicts=re.findall(r"VERDICT[:\s\u2014-]+(PROVEN|DISPROVEN|UNKNOWN)",q["content"],re.I)
        checks_list=[
            ("ledger source_job",slot["source_job"]==jid),
            ("ledger cycle/angle",slot["cycle"]=="3" and slot["angle"]=="wire-consumer"),
            ("prompt sha",hashlib.sha256(p["prompt"].encode()).hexdigest()==p["sha256"]==q["prompt_sha256"]==ix["sha256"]),
            ("prompt row",int(p["row"])==row and int(q["row"])==int(slot["row"]) and int(ix["row"])==int(slot["row"])),
            ("cycle",str(p["cycle"])==str(q["cycle"])==slot["cycle"]=="3"),
            ("angle",p["angle"]==q["angle"]==slot["angle"]=="wire-consumer"),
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
        if adj=="DISPROVEN":
            checks+=1
            bins=(W/"organelles/crates/surface-mcp/src/bin/organelle-mcp-stdio.rs").read_text(errors="ignore")
            if "build_production_host" not in bins:
                errs.append(f"{cid} production host bin anchor missing")
    return checks,errs
if __name__=="__main__":
    if "--self-test" in sys.argv:
        _,e1=check(row_override=999)
        _,e2=check(anchor_override="ANCHOR_THAT_DOES_NOT_EXIST_XYZ")
        assert any("prompt row" in e for e in e1),e1
        assert any("anchor missing" in e for e in e2),e2
        print("self-test PASS: permuted row binding and bogus anchor both detected")
    checks,errs=check()
    print(f"slots=140 (C3 generated new usable) statuses={dict(Counter(v[1] for v in T.values()))} adjudication={dict(Counter(v[0] for v in T.values()))}")
    print(f"checks={checks} errors={len(errs)}")
    for e in errs: print("ERR",e)
    sys.exit(1 if errs else 0)
