#!/usr/bin/env python3
"""Round2 new usable147 integration probe. No firing.
Chunk 2026-12-25T13:32:34Z-14:17:34Z attempts=157 usable=147 error=10
(C1-R155/158/181/167/168/169 already integrated/blocker; C2-R165/166/167/168
remain queued-existing for refire) rate_limited=0; cumulative at chunk end
attempted=1477 ok=1397 usable=1397 error=45 rate_limited=35; round2
attempts 272 (234 ok/usable distinct + 28 rate_limited + 10 error), target
437, todo 193 at chunk end. Denominators are a floor, not a freeze: firing
lane may append after this batch. At dispatch ledger integrated=1613/2000
VALID: 72 already integrated/blocker-receipt (33+39, all C1 seed-based;
binding/anchor/artifact/test/commit re-verified, status kept, model
corrected qwen->requested nvidia/nemotron-3.5-super-vl-120b-a12b, served
private/nvidia/nemotron-3.5-super-120b-a12b pinned) + 75 queued-existing
(all C2 adversarial/break). Model verdict UNKNOWN in verdict tail 147/147;
no PROVEN adopted. Adjudication vs bound source: 75 new = UNKNOWN/
integrated-blocker-receipt (adversarial mechanism not established in bound
source; anchor presence != adversarial proof; exact prerequisite = same-row
exact blocker base + adversarial suffix in blocker column). 72 keep: new
canonical UNKNOWN output does not overturn prior integrated/blocker.
Text-only is not done: this probe + receipt + commit are the artifact;
blocker-receipt is not angle closure.
Usage: probe_round2_new147.py [--self-test]
"""
import csv, hashlib, json, re, subprocess, sys
from collections import Counter
from pathlib import Path
W = Path.home() / "workspace"
BASE = W / "nim-2000-2026-12-24"
# cid -> [src,row,cycle,angle,owner,ref,block,source_path,anchor_file,anchor,disposition,adjudication,blocker]
T = {'C1-R017': ['round2:510',
             17,
             1,
             'reverify+fix',
             'organelles/ref-gtfs-rt-decode',
             'row 17 variant A',
             'row-variant-A-reverify-wire',
             'organelles/crates/ref-gtfs-rt-decode/src/lib.rs',
             'organelles/crates/ref-gtfs-rt-decode/src/lib.rs',
             'VehiclesFeed',
             'keep:integrated',
             'UNKNOWN',
             'true output P290; seed permutation corrected: seeded Pnnn!=row; adjudicated TRUE row '
             'output vs source; canonical round2 C1 fire still firing-lane; invented/BLOCKED '
             'claims not promoted'],
 'C1-R025': ['round2:500',
             25,
             1,
             'reverify+fix',
             'organelles/ref-graph-store',
             'row 25 variant A',
             'row-variant-A-reverify-wire',
             'organelles/crates/ref-graph-store/src/lib.rs',
             'organelles/crates/ref-graph-store/src/lib.rs',
             'assertions',
             'keep:integrated',
             'UNKNOWN',
             'true output P159; seed permutation corrected: seeded Pnnn!=row; adjudicated TRUE row '
             'output vs source; canonical round2 C1 fire still firing-lane; invented/BLOCKED '
             'claims not promoted'],
 'C1-R026': ['round2:502',
             26,
             1,
             'reverify+fix',
             'organelles/ref-code-graph-parse',
             'row 26 variant A',
             'row-variant-A-reverify-wire',
             'organelles/crates/ref-code-graph-parse/src/lib.rs',
             'organelles/crates/ref-code-graph-parse/src/lib.rs',
             'enclosing_functions',
             'keep:integrated',
             'UNKNOWN',
             'true output P160; seed permutation corrected: seeded Pnnn!=row; adjudicated TRUE row '
             'output vs source; canonical round2 C1 fire still firing-lane; invented/BLOCKED '
             'claims not promoted'],
 'C1-R027': ['round2:504',
             27,
             1,
             'reverify+fix',
             'organelles/ref-template-engine',
             'row 27 variant A',
             'row-variant-A-reverify-wire',
             'organelles/crates/ref-template-engine/src/lib.rs',
             'organelles/crates/ref-template-engine/src/lib.rs',
             'Organelle',
             'keep:integrated',
             'UNKNOWN',
             'true output P197; seed permutation corrected: seeded Pnnn!=row; adjudicated TRUE row '
             'output vs source; canonical round2 C1 fire still firing-lane; invented/BLOCKED '
             'claims not promoted'],
 'C1-R028': ['round2:506',
             28,
             1,
             'reverify+fix',
             'organelles/ref-mem0-client',
             'row 28 variant A',
             'row-variant-A-reverify-wire',
             'organelles/crates/ref-mem0-client/src/lib.rs',
             'organelles/crates/ref-mem0-client/src/lib.rs',
             'ApiVersion',
             'keep:integrated',
             'UNKNOWN',
             'true output P120; seed permutation corrected: seeded Pnnn!=row; adjudicated TRUE row '
             'output vs source; canonical round2 C1 fire still firing-lane; invented/BLOCKED '
             'claims not promoted'],
 'C1-R080': ['round2:512',
             80,
             1,
             'reverify+fix',
             'absurd-leadtime',
             'row 80 variant A',
             'row-variant-A-reverify-wire',
             'absurd-leadtime/src/lib.rs',
             'absurd-leadtime/src/lib.rs',
             'window_suspects',
             'keep:integrated',
             'UNKNOWN',
             'true P291; seed permutation corrected: seeded Pnnn!=row; adjudicated TRUE row output '
             'vs source; canonical round2 C1 fire still firing-lane; absurd-leadtime non-git, '
             'custody via compute receipt'],
 'C1-R081': ['round2:514',
             81,
             1,
             'reverify+fix',
             'evidence-desk-v03',
             'row 81 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'evidence-desk-v03/evidence-desk-engine/src/engine.ts',
             'metricBlocked',
             'keep:integrated',
             'DISPROVEN',
             'true P180 BLOCKED claim DISPROVEN locally: engine.ts exists+runs; seed permutation '
             'corrected: seeded Pnnn!=row; adjudicated TRUE row output vs source; canonical round2 '
             'C1 fire still firing-lane'],
 'C1-R082': ['round2:516',
             82,
             1,
             'reverify+fix',
             'evidence-desk-v03',
             'row 82 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'evidence-desk-v03/evidence-desk-engine/src/sota.ts',
             'consistencyLens',
             'keep:integrated-blocker-receipt',
             'DISPROVEN',
             'exact prerequisite: install evidence-desk-engine deps (network npm install) then '
             'vitest run; source-absent claim DISPROVEN; true P181'],
 'C1-R083': ['round2:518',
             83,
             1,
             'reverify+fix',
             'manualforge',
             'row 83 variant A',
             'row-variant-A-reverify-wire',
             'manualforge/src/main.rs',
             'manualforge/src/main.rs',
             'meta_record_hash',
             'keep:integrated',
             'UNKNOWN',
             'true P247; seed permutation corrected: seeded Pnnn!=row; adjudicated TRUE row output '
             'vs source; canonical round2 C1 fire still firing-lane'],
 'C1-R084': ['round2:520',
             84,
             1,
             'reverify+fix',
             'manualforge',
             'row 84 variant A',
             'row-variant-A-reverify-wire',
             'manualforge/src/main.rs',
             'manualforge/src/main.rs',
             'meta_record_hash',
             'keep:integrated',
             'UNKNOWN',
             'true P248; seed permutation corrected: seeded Pnnn!=row; adjudicated TRUE row output '
             'vs source; canonical round2 C1 fire still firing-lane'],
 'C1-R085': ['round2:522',
             85,
             1,
             'reverify+fix',
             'manualforge',
             'row 85 variant A',
             'row-variant-A-reverify-wire',
             'manualforge/src/main.rs',
             'manualforge/src/main.rs',
             'meta_record_hash',
             'keep:integrated',
             'UNKNOWN',
             'true P075; seed permutation corrected: seeded Pnnn!=row; adjudicated TRUE row output '
             'vs source; canonical round2 C1 fire still firing-lane; no-cmd_clauses claim '
             'DISPROVEN, exists+runs; unsigned verify refused'],
 'C1-R086': ['round2:524',
             86,
             1,
             'reverify+fix',
             'manualforge',
             'row 86 variant A',
             'row-variant-A-reverify-wire',
             'manualforge/src/main.rs',
             'manualforge/src/main.rs',
             'meta_record_hash',
             'keep:integrated',
             'DISPROVEN',
             'true P131; seed permutation corrected: seeded Pnnn!=row; adjudicated TRUE row output '
             'vs source; canonical round2 C1 fire still firing-lane; no-cmd_clauses claim '
             'DISPROVEN, exists+runs; unsigned verify refused'],
 'C1-R108': ['round2:526',
             108,
             1,
             'reverify+fix',
             'cloudflare',
             'row 108 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'custom-connectors/custom.legacy-cloudflare/bin/cf.py',
             'cmd_set_bindings',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'RETIRED v1 ATLAS: exact prerequisite to reopen = Zack un-retire decision; true P132'],
 'C1-R109': ['round2:528',
             109,
             1,
             'reverify+fix',
             'cloudflare',
             'row 109 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'custom-connectors/custom.legacy-cloudflare/bin/cf.py',
             'cmd_set_bindings',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'RETIRED v1 BEACON: exact prerequisite to reopen = Zack un-retire decision; true '
             'P133'],
 'C1-R110': ['round2:530',
             110,
             1,
             'reverify+fix',
             'cloudflare',
             'row 110 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'custom-connectors/custom.legacy-cloudflare/bin/cf.py',
             'cmd_set_bindings',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'RETIRED v1 CINDER: exact prerequisite to reopen = Zack un-retire decision; true '
             'P134'],
 'C1-R111': ['round2:532',
             111,
             1,
             'reverify+fix',
             'cloudflare',
             'row 111 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'custom-connectors/custom.legacy-cloudflare/bin/cf.py',
             'cmd_set_bindings',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'RETIRED v1 DUNE: exact prerequisite to reopen = Zack un-retire decision; true P135'],
 'C1-R112': ['round2:534',
             112,
             1,
             'reverify+fix',
             'cloudflare',
             'row 112 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'custom-connectors/custom.legacy-cloudflare/bin/cf.py',
             'cmd_set_bindings',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'RETIRED v1 FABLE: exact prerequisite to reopen = Zack un-retire decision; true P136'],
 'C1-R113': ['round2:536',
             113,
             1,
             'reverify+fix',
             'lucidota-vm',
             'row 113 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'nim-2000-2026-12-24/integration-ledger.csv',
             'C1-R113',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'RETIRED v1 EMBER: exact prerequisite to reopen = Zack un-retire decision; true P292'],
 'C1-R153': ['round2:406',
             153,
             1,
             'reverify+fix',
             'cerebras',
             'row 153 variant A',
             'row-variant-A-reverify-wire',
             'exchange/worker.js',
             'exchange/worker.js',
             'policy_version',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized serving probe + served-model attestation (firing lane '
             'owns, this lane no firing); exact model in matrix+register verified; true P211 seed '
             'permutation corrected'],
 'C1-R154': ['round2:408',
             154,
             1,
             'reverify+fix',
             'mistral',
             'row 154 variant A',
             'row-variant-A-reverify-wire',
             'exchange/worker.js',
             'exchange/worker.js',
             'policy_version',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized serving probe + served-model attestation (firing lane '
             'owns, this lane no firing); exact model in matrix+register verified; true P212 seed '
             'permutation corrected'],
 'C1-R156': ['round2:412',
             156,
             1,
             'reverify+fix',
             'cloudflare',
             'row 156 variant A',
             'row-variant-A-reverify-wire',
             'exchange/worker.js',
             'exchange/worker.js',
             'policy_version',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized serving probe + served-model attestation (firing lane '
             'owns, this lane no firing); exact model in matrix+register verified; true P126 seed '
             'permutation corrected'],
 'C1-R157': ['round2:414',
             157,
             1,
             'reverify+fix',
             'nvidia',
             'row 157 variant A',
             'row-variant-A-reverify-wire',
             'exchange/worker.js',
             'exchange/worker.js',
             'policy_version',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized serving probe + served-model attestation (firing lane '
             'owns, this lane no firing); exact model in matrix+register verified; true P214 seed '
             'permutation corrected'],
 'C1-R159': ['round2:418',
             159,
             1,
             'reverify+fix',
             'ai-router',
             'row 159 variant A',
             'row-variant-A-reverify-wire',
             'exchange/worker.js',
             'exchange/worker.js',
             'policy_version',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized serving probe + served-model attestation (firing lane '
             'owns, this lane no firing); exact model in matrix+register verified; true P215 seed '
             'permutation corrected'],
 'C1-R160': ['round2:420',
             160,
             1,
             'reverify+fix',
             'openrouter',
             'row 160 variant A',
             'row-variant-A-reverify-wire',
             'exchange/worker.js',
             'exchange/worker.js',
             'policy_version',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized serving probe + served-model attestation (firing lane '
             'owns, this lane no firing); exact model in matrix+register verified; true P216 seed '
             'permutation corrected'],
 'C1-R161': ['round2:422',
             161,
             1,
             'reverify+fix',
             'local',
             'row 161 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'apploop-wiring/indy-reads/run-dry.sh',
             'invocation',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: recover donor model/schema/manifest + provenance then bind '
             'existing policy/selection contracts (no bound local source, bounded); true P065 seed '
             'permutation corrected'],
 'C1-R162': ['round2:424',
             162,
             1,
             'reverify+fix',
             'local',
             'row 162 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'apploop-wiring/indy-reads/run-dry.sh',
             'invocation',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: recover donor model/schema/manifest + provenance then bind '
             'existing policy/selection contracts (no bound local source, bounded); true P217 seed '
             'permutation corrected'],
 'C1-R163': ['round2:426',
             163,
             1,
             'reverify+fix',
             'local',
             'row 163 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'nim-2000-2026-12-24/integration-ledger.csv',
             'C1-R163',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: recover donor model/schema/manifest + provenance then bind '
             'existing policy/selection contracts (no bound local source, bounded); true P286 seed '
             'permutation corrected'],
 'C1-R164': ['round2:538',
             164,
             1,
             'reverify+fix',
             'full-send/wo-200/wo031-fixture',
             'row 164 variant A',
             'row-variant-A-reverify-wire',
             'full-send/wo-200/wo031-fixture/src/main.rs',
             'full-send/wo-200/wo031-fixture/src/main.rs',
             'staging',
             'keep:integrated',
             'UNKNOWN',
             'true P137; seed permutation corrected; adjudicated TRUE row output vs source; '
             "canonical round2 C1 firing lane's"],
 'C1-R165': ['round2:540',
             165,
             1,
             'reverify+fix',
             'filtertest',
             'row 165 variant A',
             'row-variant-A-reverify-wire',
             'filtertest/src/main.rs',
             'filtertest/src/main.rs',
             'rule_map',
             'keep:integrated',
             'UNKNOWN',
             'true P293; seed permutation corrected; adjudicated TRUE row output vs source; '
             "canonical round2 C1 firing lane's"],
 'C1-R166': ['round2:542',
             166,
             1,
             'reverify+fix',
             'pouw-mesh/rs',
             'row 166 variant A',
             'row-variant-A-reverify-wire',
             'pouw-mesh/rs/src/property.rs',
             'pouw-mesh/rs/src/property.rs',
             'conservation_holds_for_all_op_sequences',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of non-git owner source + per-row acceptance '
             'suite + wired consumer (source present, acceptance UNKNOWN)'],
 'C1-R182': ['round2:430',
             182,
             1,
             'reverify+fix',
             'router-capindex',
             'row 182 variant A',
             'row-variant-A-reverify-wire',
             'aggravated-98-wave2/louisiana-recovered/src/crates/router-capindex/src/lib.rs',
             'aggravated-98-wave2/louisiana-recovered/src/crates/router-capindex/src/lib.rs',
             'TypeExpr',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: recover + hash-pin canonical owner source tree (top-level absent '
             'bounded; copies elsewhere identity unadjudicated)'],
 'C1-R183': ['round2:432',
             183,
             1,
             'reverify+fix',
             'router-compose',
             'row 183 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'nim-2000-2026-12-24/integration-ledger.csv',
             'C1-R183',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'true P183=Row169 panopticon; seed permutation Pnnn!=Rnnn corrected, adjudicated TRUE '
             'row; exact prerequisite: git custody landing of non-git owner source + per-row '
             'acceptance suite + wired consumer; canonical round2 C1-R183 still firing-lane, not '
             'adjudicated here'],
 'C1-R184': ['round2:434',
             184,
             1,
             'reverify+fix',
             'babel',
             'row 184 variant A',
             'row-variant-A-reverify-wire',
             'babel/src/checker.rs',
             'babel/src/checker.rs',
             'CheckResult',
             'keep:integrated',
             'UNKNOWN',
             'residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; '
             'true P066 seed permutation corrected'],
 'C1-R185': ['round2:436',
             185,
             1,
             'reverify+fix',
             'graphapp',
             'row 185 variant A',
             'row-variant-A-reverify-wire',
             'aggravated-98-wave2/louisiana-recovered/src/crates/graphapp/src/runtime.rs',
             'aggravated-98-wave2/louisiana-recovered/src/crates/graphapp/src/runtime.rs',
             'DZIG_MAX_BATCH_PER_MILLE',
             'keep:integrated',
             'UNKNOWN',
             'residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; '
             'true P166 seed permutation corrected'],
 'C1-R186': ['round2:438',
             186,
             1,
             'reverify+fix',
             'graphapp',
             'row 186 variant A',
             'row-variant-A-reverify-wire',
             'aggravated-98-wave2/louisiana-recovered/src/crates/graphapp/src/kernels.rs',
             'aggravated-98-wave2/louisiana-recovered/src/crates/graphapp/src/kernels.rs',
             'PARALLEL_MIN_EDGES',
             'keep:integrated',
             'UNKNOWN',
             'residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; '
             'true P167 seed permutation corrected'],
 'C1-R187': ['round2:508',
             187,
             1,
             'reverify+fix',
             'graphapp',
             'row 187 variant A',
             'row-variant-A-reverify-wire',
             'aggravated-98-wave2/louisiana-recovered/src/crates/graphapp/src/merge.rs',
             'aggravated-98-wave2/louisiana-recovered/src/crates/graphapp/src/merge.rs',
             'PropositionContext',
             'keep:integrated',
             'UNKNOWN',
             'residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; '
             'true P067 seed permutation corrected'],
 'C1-R188': ['round2:440',
             188,
             1,
             'reverify+fix',
             'lowland',
             'row 188 variant A',
             'row-variant-A-reverify-wire',
             'aggravated-98-wave2/louisiana-recovered/src/crates/lowland/src/claim.rs',
             'aggravated-98-wave2/louisiana-recovered/src/crates/lowland/src/claim.rs',
             'validate_claim',
             'keep:integrated',
             'UNKNOWN',
             'residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; '
             'true P287 seed permutation corrected'],
 'C1-R189': ['round2:442',
             189,
             1,
             'reverify+fix',
             'luci2ota-bin',
             'row 189 variant A',
             'row-variant-A-reverify-wire',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-bin/src/store.rs',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-bin/src/store.rs',
             'SqliteStore',
             'keep:integrated',
             'DISPROVEN',
             'true P189=Row53 fabric-adapters unwired DISPROVEN stands; seed permutation '
             'corrected, adjudicated TRUE row; residual: no non-test consumer; canonical round2 '
             'C1-R189 still firing-lane'],
 'C1-R191': ['round2:444',
             191,
             1,
             'reverify+fix',
             'luci2ota-core',
             'row 191 variant A',
             'row-variant-A-reverify-wire',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-core/src/evidence.rs',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-core/src/evidence.rs',
             'EVIDENCE_SIG_DOMAIN',
             'keep:integrated',
             'UNKNOWN',
             'true P191=Row179 router-empirical (recovered tree 12 tests 9405fe7); seed '
             'permutation corrected, adjudicated TRUE row; P191 skeleton not merged; canonical '
             'round2 C1-R191 still firing-lane'],
 'C1-R194': ['round2:550',
             194,
             1,
             'reverify+fix',
             'luci2ota-layer4',
             'row 194 variant A',
             'row-variant-A-reverify-wire',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer4/src/docforge.rs',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer4/src/docforge.rs',
             'parse_numbered_heading',
             'keep:integrated',
             'UNKNOWN',
             'true P194=Row232 warroom pack present, C1-R232 PROVEN 56bf0f2; seed permutation '
             'corrected, adjudicated TRUE row; Rust port text not merged; canonical round2 C1-R194 '
             'still firing-lane'],
 'C1-R195': ['round2:446',
             195,
             1,
             'reverify+fix',
             'full-send/projects/krampus-chimney/chimney-etl',
             'row 195 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/.tmp/b8-recon/app/pt-coin/src/lib.rs',
             'inputs',
             'keep:integrated',
             'DISPROVEN',
             'true P195=Row233 provider adapters no non-test register consumer DISPROVEN; seed '
             'permutation corrected, adjudicated TRUE row; canonical round2 C1-R195 still '
             'firing-lane'],
 'C1-R196': ['round2:448',
             196,
             1,
             'reverify+fix',
             'chimney-etl/etl-exchange + organelle-core-adapter',
             'row 196 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/krampus-chimney/chimney-etl/etl-exchange/src/lib.rs',
             'exchange',
             'keep:integrated',
             'DISPROVEN',
             'true P196=Row234 rate limiters: nvidia_rpm 39 strict rolling already, P196 '
             'token-bucket claim DISPROVEN; seed permutation corrected, adjudicated TRUE row; '
             'canonical round2 C1-R196 still firing-lane'],
 'C1-R197': ['round2:450',
             197,
             1,
             'reverify+fix',
             'chimney-etl/etl-retrieve',
             'row 197 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/krampus-chimney/chimney-etl/etl-retrieve/src/lib.rs',
             'load_vec_extension',
             'keep:integrated',
             'UNKNOWN',
             'true P197=Row27 ref-template-engine, C1-R027 integrated 796b352; seed permutation '
             'corrected, adjudicated TRUE row; placeholder diff not merged; canonical round2 '
             'C1-R197 still firing-lane'],
 'C1-R198': ['round2:452',
             198,
             1,
             'reverify+fix',
             'chimney-etl',
             'row 198 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/krampus-chimney/chimney-etl/etl-guard/src/lib.rs',
             'integration',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'true P198=Row90 NIM other ids, registry listing!=serving; seed permutation '
             'corrected, adjudicated TRUE row; exact prerequisite: authorized live serving probe '
             '(firing lane, no firing here); canonical round2 C1-R198 still firing-lane'],
 'C1-R199': ['round2:454',
             199,
             1,
             'reverify+fix',
             'chimney-etl',
             'row 199 variant A',
             'row-variant-A-reverify-wire',
             'full-send/projects/krampus-chimney/chimney-etl/etl-load-embeddings/src/arrow_rows.rs',
             'full-send/projects/krampus-chimney/chimney-etl/etl-load-embeddings/src/arrow_rows.rs',
             'embedding_rows',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'true P199=Row99 NIM nemotron-3-ultra-550b-a55b in registry, serving UNKNOWN; seed '
             'permutation corrected, adjudicated TRUE row; exact prerequisite: authorized live '
             'serving probe (firing lane, no firing here); canonical round2 C1-R199 still '
             'firing-lane'],
 'C1-R200': ['round2:456',
             200,
             1,
             'reverify+fix',
             'chimney-etl',
             'row 200 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/krampus-chimney/chimney-etl/etl-duck/src/lib.rs',
             'etl_duck_error_suggestion_present',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'true P200=Row100 NIM nemotron-3.5-lightning in registry, serving UNKNOWN; seed '
             'permutation corrected, adjudicated TRUE row; exact prerequisite: authorized live '
             'serving probe (firing lane, no firing here); canonical round2 C1-R200 still '
             'firing-lane'],
 'C1-R201': ['round2:458',
             201,
             1,
             'reverify+fix',
             'chimney-etl',
             'row 201 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/krampus-chimney/chimney-etl/chimney/src/main.rs',
             'Commands',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: recover + hash-pin canonical owner source tree (top-level absent '
             'bounded; copies elsewhere identity unadjudicated)'],
 'C1-R202': ['round2:460',
             202,
             1,
             'reverify+fix',
             'polymath-factory/work-r1/exchange-rs-probe',
             'row 202 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'polymath-factory/work-r1/exchange-rs-probe/exchange-core/src/lib.rs',
             'inference',
             'keep:integrated',
             'UNKNOWN',
             'residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; '
             'true P172 seed permutation corrected'],
 'C1-R203': ['round2:462',
             203,
             1,
             'reverify+fix',
             'polymath-factory/work-r1/organeyes',
             'row 203 variant A',
             'row-variant-A-reverify-wire',
             'polymath-factory/work-r1/organeyes/dispatch.py',
             'polymath-factory/work-r1/organeyes/dispatch.py',
             'parse_prereqs',
             'keep:integrated',
             'UNKNOWN',
             'residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; '
             'true P070 seed permutation corrected'],
 'C1-R204': ['round2:464',
             204,
             1,
             'reverify+fix',
             'polymath-factory/work-r1/organeyes-oneshot (+ organeyes/src)',
             'row 204 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'polymath-factory/work-r1/organeyes-oneshot/src/main.rs',
             'analytics',
             'keep:integrated',
             'UNKNOWN',
             'residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; '
             'true P173 seed permutation corrected'],
 'C1-R205': ['round2:466',
             205,
             1,
             'reverify+fix',
             'full-throttle/ontology',
             'row 205 variant A',
             'row-variant-A-reverify-wire',
             'full-throttle/ontology/slot4-contracts/validate.py',
             'full-throttle/ontology/slot4-contracts/validate.py',
             'check_membership_one_active_per_pair',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of non-git owner source + per-row acceptance '
             'suite + wired consumer (source present, acceptance UNKNOWN)'],
 'C1-R206': ['round2:468',
             206,
             1,
             'reverify+fix',
             'full-throttle/recursive-repr',
             'row 206 variant A',
             'row-variant-A-reverify-wire',
             'full-throttle/recursive-repr/src/lib.rs',
             'full-throttle/recursive-repr/src/lib.rs',
             'ProjectedPattern',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of non-git owner source + per-row acceptance '
             'suite + wired consumer (source present, acceptance UNKNOWN)'],
 'C1-R207': ['round2:470',
             207,
             1,
             'reverify+fix',
             'full-throttle/micrographs',
             'row 207 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-throttle/micrographs/src/main.rs',
             'EdgeList',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of non-git owner source + per-row acceptance '
             'suite + wired consumer (source present, acceptance UNKNOWN)'],
 'C1-R208': ['round2:472',
             208,
             1,
             'reverify+fix',
             'full-throttle/muse-run',
             'row 208 variant A',
             'row-variant-A-reverify-wire',
             'full-throttle/muse-run/extract.py',
             'full-throttle/muse-run/extract.py',
             'tokens',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of non-git owner source + per-row acceptance '
             'suite + wired consumer (source present, acceptance UNKNOWN)'],
 'C1-R209': ['round2:474',
             209,
             1,
             'reverify+fix',
             'full-throttle/hypertimeline',
             'row 209 variant A',
             'row-variant-A-reverify-wire',
             'full-throttle/hypertimeline/slot3b_dryrun.py',
             'full-throttle/hypertimeline/slot3b_dryrun.py',
             'top_anchors',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of non-git owner source + per-row acceptance '
             'suite + wired consumer (source present, acceptance UNKNOWN)'],
 'C1-R210': ['round2:476',
             210,
             1,
             'reverify+fix',
             'full-throttle/retrieval-causal-work',
             'row 210 variant A',
             'row-variant-A-reverify-wire',
             'full-throttle/retrieval-causal-work/benchmark.py',
             'full-throttle/retrieval-causal-work/benchmark.py',
             'hybrid_rank',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of non-git owner source + per-row acceptance '
             'suite + wired consumer (source present, acceptance UNKNOWN)'],
 'C1-R211': ['round2:478',
             211,
             1,
             'reverify+fix',
             'full-throttle/not-chaos-data',
             'row 211 variant A',
             'row-variant-A-reverify-wire',
             'full-throttle/not-chaos-data/pipeline.py',
             'full-throttle/not-chaos-data/pipeline.py',
             'build_graph',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of non-git owner source + per-row acceptance '
             'suite + wired consumer (source present, acceptance UNKNOWN)'],
 'C1-R212': ['round2:552',
             212,
             1,
             'reverify+fix',
             'full-throttle/ledger-repair',
             'row 212 variant A',
             'row-variant-A-reverify-wire',
             'full-throttle/ledger-repair/swap.py',
             'full-throttle/ledger-repair/swap.py',
             'EXPECTED_TORN_LINES',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of non-git owner source + per-row acceptance '
             'suite + wired consumer (source present, acceptance UNKNOWN)'],
 'C1-R213': ['round2:554',
             213,
             1,
             'reverify+fix',
             'full-throttle/attack-battery-2',
             'row 213 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-throttle/attack-battery-2/scripts/leakage_check.py',
             'selftest',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of non-git owner source + per-row acceptance '
             'suite + wired consumer (source present, acceptance UNKNOWN)'],
 'C1-R214': ['round2:556',
             214,
             1,
             'reverify+fix',
             'full-send (root + tools/)',
             'row 214 variant A',
             'row-variant-A-reverify-wire',
             'full-send/brief-lint.sh',
             'full-send/brief-lint.sh',
             'deterministic',
             'keep:integrated',
             'UNKNOWN',
             'residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; '
             'true P250 seed permutation corrected'],
 'C1-R215': ['round2:558',
             215,
             1,
             'reverify+fix',
             'full-send/wo-200',
             'row 215 variant A',
             'row-variant-A-reverify-wire',
             'full-send/wo-200/hash-tool/src/main.rs',
             'full-send/wo-200/hash-tool/src/main.rs',
             'sha256',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: per-crate/per-harness acceptance + git custody landing; '
             'aggregate/scratch/evidence tree != verified'],
 'C1-R216': ['round2:560',
             216,
             1,
             'reverify+fix',
             'full-send/projects/krampus-chimney/krampus-express/krx-scheduler',
             'row 216 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/.tmp/b8-recon/app/pt-coin/src/lib.rs',
             'inputs',
             'keep:integrated',
             'UNKNOWN',
             'residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; '
             'true P184 seed permutation corrected'],
 'C1-R217': ['round2:480',
             217,
             1,
             'reverify+fix',
             'polymath-factory',
             'row 217 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'polymath-factory/diff-pagerank/src/lib.rs',
             'target',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'true P217=Row162 Indy polycareer, no bound source; seed permutation corrected, '
             'adjudicated TRUE row; exact prerequisite: recover donor model/schema/manifest + '
             'provenance then bind policy/selection contracts; canonical round2 C1-R217 still '
             'firing-lane'],
 'C1-R235': ['round2:482',
             235,
             1,
             'reverify+fix',
             'compute (root)',
             'row 235 variant A',
             'row-variant-A-reverify-wire',
             'compute/burn.py',
             'compute/burn.py',
             '_shadow_quota_observation',
             'keep:integrated',
             'UNKNOWN',
             'residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; '
             'true P222 seed permutation corrected'],
 'C1-R252': ['round2:484',
             252,
             1,
             'reverify+fix',
             'compute/pipeline',
             'row 252 variant A',
             'row-variant-A-reverify-wire',
             'compute/pipeline/live_adapters.py',
             'compute/pipeline/live_adapters.py',
             'DeepSeekDirectAdapter',
             'keep:integrated',
             'UNKNOWN',
             'residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; '
             'true P223 seed permutation corrected'],
 'C1-R253': ['round2:486',
             253,
             1,
             'reverify+fix',
             'compute/twotier',
             'row 253 variant A',
             'row-variant-A-reverify-wire',
             'compute/twotier/src/lib.rs',
             'compute/twotier/src/lib.rs',
             'TASK_CLASS_REASONING',
             'keep:integrated',
             'UNKNOWN',
             'residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; '
             'true P071 seed permutation corrected'],
 'C1-R254': ['round2:488',
             254,
             1,
             'reverify+fix',
             'compute/etl-scaffold',
             'row 254 variant A',
             'row-variant-A-reverify-wire',
             'compute/etl-scaffold/krx-etl/src/lib.rs',
             'compute/etl-scaffold/krx-etl/src/lib.rs',
             'ETL_PIPELINE_VERSION',
             'keep:integrated',
             'UNKNOWN',
             'residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; '
             'true P100 seed permutation corrected'],
 'C1-R270': ['round2:490',
             270,
             1,
             'reverify+fix',
             'factory-takeover/scratch-repair/as-found',
             'row 270 variant A',
             'row-variant-A-reverify-wire',
             'factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-spine/src/lib.rs',
             'factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-spine/src/lib.rs',
             'enumerate_assertions',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: per-crate/per-harness acceptance + git custody landing; '
             'aggregate/scratch/evidence tree != verified'],
 'C1-R271': ['round2:492',
             271,
             1,
             'reverify+fix',
             'factory-takeover/scratch-repair/as-found',
             'row 271 variant A',
             'row-variant-A-reverify-wire',
             'factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-rail/src/lib.rs',
             'factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-rail/src/lib.rs',
             'fingerprint',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: per-crate/per-harness acceptance + git custody landing; '
             'aggregate/scratch/evidence tree != verified'],
 'C1-R272': ['round2:494',
             272,
             1,
             'reverify+fix',
             'factory-takeover/scratch-repair/as-found',
             'row 272 variant A',
             'row-variant-A-reverify-wire',
             'factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-mcp/src/lib.rs',
             'factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-mcp/src/lib.rs',
             'projection',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: per-crate/per-harness acceptance + git custody landing; '
             'aggregate/scratch/evidence tree != verified'],
 'C1-R273': ['round2:496',
             273,
             1,
             'reverify+fix',
             'factory-takeover/scratch-repair/as-found',
             'row 273 variant A',
             'row-variant-A-reverify-wire',
             'factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-backfill/src/lib.rs',
             'factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-backfill/src/lib.rs',
             'Reconciliation',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: per-crate/per-harness acceptance + git custody landing; '
             'aggregate/scratch/evidence tree != verified'],
 'C1-R274': ['round2:498',
             274,
             1,
             'reverify+fix',
             'factory-takeover/before-mcp',
             'row 274 variant A',
             'row-variant-A-reverify-wire',
             'factory-takeover-2026-11-24/before-mcp/receipt.server.py',
             'factory-takeover-2026-11-24/before-mcp/receipt.server.py',
             'verify',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: per-crate/per-harness acceptance + git custody landing; '
             'aggregate/scratch/evidence tree != verified'],
 'C2-R017': ['round2:511',
             17,
             2,
             'adversarial/break',
             'organelles/ref-gtfs-rt-decode',
             'row 17 variant B',
             'row-variant-B-adversarial',
             'organelles/crates/ref-gtfs-rt-decode/src/lib.rs',
             'organelles/crates/ref-gtfs-rt-decode/src/lib.rs',
             'VehiclesFeed',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + per-invocation receipt incl denials beyond registration '
             'presence; adversarial/break UNKNOWN: executed negative/malformed/denial + '
             'crash-replay controls against owner mechanism not established in bound source (no '
             'firing); prerequisite land/run adversarial suite proving fail-closed behaviour, or '
             'exact blocker above clears first'],
 'C2-R025': ['round2:501',
             25,
             2,
             'adversarial/break',
             'organelles/ref-graph-store',
             'row 25 variant B',
             'row-variant-B-adversarial',
             'organelles/crates/ref-graph-store/src/lib.rs',
             'organelles/crates/ref-graph-store/src/lib.rs',
             'assertions',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + per-invocation receipt incl denials beyond registration '
             'presence; adversarial/break UNKNOWN: executed negative/malformed/denial + '
             'crash-replay controls against owner mechanism not established in bound source (no '
             'firing); prerequisite land/run adversarial suite proving fail-closed behaviour, or '
             'exact blocker above clears first'],
 'C2-R026': ['round2:503',
             26,
             2,
             'adversarial/break',
             'organelles/ref-code-graph-parse',
             'row 26 variant B',
             'row-variant-B-adversarial',
             'organelles/crates/ref-code-graph-parse/src/lib.rs',
             'organelles/crates/ref-code-graph-parse/src/lib.rs',
             'enclosing_functions',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; adversarial/break '
             'UNKNOWN: executed negative/malformed/denial + crash-replay controls against owner '
             'mechanism not established in bound source (no firing); prerequisite land/run '
             'adversarial suite proving fail-closed behaviour, or exact blocker above clears '
             'first'],
 'C2-R027': ['round2:505',
             27,
             2,
             'adversarial/break',
             'organelles/ref-template-engine',
             'row 27 variant B',
             'row-variant-B-adversarial',
             'organelles/crates/ref-template-engine/src/lib.rs',
             'organelles/crates/ref-template-engine/src/lib.rs',
             'Organelle',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + per-invocation receipt incl denials beyond registration '
             'presence; adversarial/break UNKNOWN: executed negative/malformed/denial + '
             'crash-replay controls against owner mechanism not established in bound source (no '
             'firing); prerequisite land/run adversarial suite proving fail-closed behaviour, or '
             'exact blocker above clears first'],
 'C2-R028': ['round2:507',
             28,
             2,
             'adversarial/break',
             'organelles/ref-mem0-client',
             'row 28 variant B',
             'row-variant-B-adversarial',
             'organelles/crates/ref-mem0-client/src/lib.rs',
             'organelles/crates/ref-mem0-client/src/lib.rs',
             'ApiVersion',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + per-invocation receipt incl denials beyond registration '
             'presence; adversarial/break UNKNOWN: executed negative/malformed/denial + '
             'crash-replay controls against owner mechanism not established in bound source (no '
             'firing); prerequisite land/run adversarial suite proving fail-closed behaviour, or '
             'exact blocker above clears first'],
 'C2-R080': ['round2:513',
             80,
             2,
             'adversarial/break',
             'absurd-leadtime',
             'row 80 variant B',
             'row-variant-B-adversarial',
             'absurd-leadtime/src/lib.rs',
             'absurd-leadtime/src/lib.rs',
             'window_suspects',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'absurd-leadtime non-git, custody via compute receipt; adversarial/break UNKNOWN: '
             'executed negative/malformed/denial + crash-replay controls against owner mechanism '
             'not established in bound source (no firing); prerequisite land/run adversarial suite '
             'proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R081': ['round2:515',
             81,
             2,
             'adversarial/break',
             'evidence-desk-v03',
             'row 81 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'evidence-desk-v03/evidence-desk-engine/src/engine.ts',
             'metricBlocked',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; adversarial/break '
             'UNKNOWN: executed negative/malformed/denial + crash-replay controls against owner '
             'mechanism not established in bound source (no firing); prerequisite land/run '
             'adversarial suite proving fail-closed behaviour, or exact blocker above clears '
             'first'],
 'C2-R082': ['round2:517',
             82,
             2,
             'adversarial/break',
             'evidence-desk-v03',
             'row 82 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'evidence-desk-v03/evidence-desk-engine/src/sota.ts',
             'consistencyLens',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'install evidence-desk-engine deps (network npm install, node_modules absent) then '
             'vitest run; source present, runtime unexecuted; adversarial/break UNKNOWN: executed '
             'negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite '
             'proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R083': ['round2:519',
             83,
             2,
             'adversarial/break',
             'manualforge',
             'row 83 variant B',
             'row-variant-B-adversarial',
             'manualforge/src/main.rs',
             'manualforge/src/main.rs',
             'meta_record_hash',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; adversarial/break '
             'UNKNOWN: executed negative/malformed/denial + crash-replay controls against owner '
             'mechanism not established in bound source (no firing); prerequisite land/run '
             'adversarial suite proving fail-closed behaviour, or exact blocker above clears '
             'first'],
 'C2-R084': ['round2:521',
             84,
             2,
             'adversarial/break',
             'manualforge',
             'row 84 variant B',
             'row-variant-B-adversarial',
             'manualforge/src/main.rs',
             'manualforge/src/main.rs',
             'meta_record_hash',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; adversarial/break '
             'UNKNOWN: executed negative/malformed/denial + crash-replay controls against owner '
             'mechanism not established in bound source (no firing); prerequisite land/run '
             'adversarial suite proving fail-closed behaviour, or exact blocker above clears '
             'first'],
 'C2-R085': ['round2:523',
             85,
             2,
             'adversarial/break',
             'manualforge',
             'row 85 variant B',
             'row-variant-B-adversarial',
             'manualforge/src/main.rs',
             'manualforge/src/main.rs',
             'meta_record_hash',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'no-cmd_clauses claim DISPROVEN, exists+runs; unsigned verify refused; '
             'adversarial/break UNKNOWN: executed negative/malformed/denial + crash-replay '
             'controls against owner mechanism not established in bound source (no firing); '
             'prerequisite land/run adversarial suite proving fail-closed behaviour, or exact '
             'blocker above clears first'],
 'C2-R086': ['round2:525',
             86,
             2,
             'adversarial/break',
             'manualforge',
             'row 86 variant B',
             'row-variant-B-adversarial',
             'manualforge/src/main.rs',
             'manualforge/src/main.rs',
             'meta_record_hash',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'no-cmd_clauses claim DISPROVEN, exists+runs; unsigned verify refused; '
             'adversarial/break UNKNOWN: executed negative/malformed/denial + crash-replay '
             'controls against owner mechanism not established in bound source (no firing); '
             'prerequisite land/run adversarial suite proving fail-closed behaviour, or exact '
             'blocker above clears first'],
 'C2-R108': ['round2:527',
             108,
             2,
             'adversarial/break',
             'cloudflare',
             'row 108 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'custom-connectors/custom.legacy-cloudflare/bin/cf.py',
             'cmd_set_bindings',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'RETIRED v1 agent in little-people/v1-rejected; exact prerequisite to reopen = Zack '
             'un-retire decision; adversarial/break UNKNOWN: executed negative/malformed/denial + '
             'crash-replay controls against owner mechanism not established in bound source (no '
             'firing); prerequisite land/run adversarial suite proving fail-closed behaviour, or '
             'exact blocker above clears first'],
 'C2-R109': ['round2:529',
             109,
             2,
             'adversarial/break',
             'cloudflare',
             'row 109 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'custom-connectors/custom.legacy-cloudflare/bin/cf.py',
             'cmd_set_bindings',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'RETIRED v1 agent in little-people/v1-rejected; exact prerequisite to reopen = Zack '
             'un-retire decision; adversarial/break UNKNOWN: executed negative/malformed/denial + '
             'crash-replay controls against owner mechanism not established in bound source (no '
             'firing); prerequisite land/run adversarial suite proving fail-closed behaviour, or '
             'exact blocker above clears first'],
 'C2-R110': ['round2:531',
             110,
             2,
             'adversarial/break',
             'cloudflare',
             'row 110 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'custom-connectors/custom.legacy-cloudflare/bin/cf.py',
             'cmd_set_bindings',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'RETIRED v1 agent in little-people/v1-rejected; exact prerequisite to reopen = Zack '
             'un-retire decision; adversarial/break UNKNOWN: executed negative/malformed/denial + '
             'crash-replay controls against owner mechanism not established in bound source (no '
             'firing); prerequisite land/run adversarial suite proving fail-closed behaviour, or '
             'exact blocker above clears first'],
 'C2-R111': ['round2:533',
             111,
             2,
             'adversarial/break',
             'cloudflare',
             'row 111 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'custom-connectors/custom.legacy-cloudflare/bin/cf.py',
             'cmd_set_bindings',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'RETIRED v1 DUNE: exact prerequisite to reopen = Zack un-retire decision; '
             'adversarial/break UNKNOWN: executed negative/malformed/denial + crash-replay '
             'controls against owner mechanism not established in bound source (no firing); '
             'prerequisite land/run adversarial suite proving fail-closed behaviour, or exact '
             'blocker above clears first'],
 'C2-R112': ['round2:535',
             112,
             2,
             'adversarial/break',
             'cloudflare',
             'row 112 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'custom-connectors/custom.legacy-cloudflare/bin/cf.py',
             'cmd_set_bindings',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'RETIRED v1 agent in little-people/v1-rejected; exact prerequisite to reopen = Zack '
             'un-retire decision; adversarial/break UNKNOWN: executed negative/malformed/denial + '
             'crash-replay controls against owner mechanism not established in bound source (no '
             'firing); prerequisite land/run adversarial suite proving fail-closed behaviour, or '
             'exact blocker above clears first'],
 'C2-R113': ['round2:537',
             113,
             2,
             'adversarial/break',
             'lucidota-vm',
             'row 113 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'nim-2000-2026-12-24/integration-ledger.csv',
             'C2-R113',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'custody: EXTERNAL-NO-LOCAL-SOURCE — integration = recovery+hash-pin or '
             'blocker/retire receipt; adversarial/break UNKNOWN: executed '
             'negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite '
             'proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R152': ['round2:405',
             152,
             2,
             'adversarial/break',
             'groq',
             'row 152 variant B',
             'row-variant-B-adversarial',
             'exchange/worker.js',
             'exchange/worker.js',
             'policy_version',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'authorized serving probe + served-model attestation (no firing in this lane); exact '
             'model in matrix+register verified, listing != serving; adversarial/break UNKNOWN: '
             'executed negative/malformed/denial + crash-replay controls against owner mechanism '
             'not established in bound source (no firing); prerequisite land/run adversarial suite '
             'proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R153': ['round2:407',
             153,
             2,
             'adversarial/break',
             'cerebras',
             'row 153 variant B',
             'row-variant-B-adversarial',
             'exchange/worker.js',
             'exchange/worker.js',
             'policy_version',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'authorized serving probe + served-model attestation (no firing in this lane); exact '
             'model in matrix+register verified, listing != serving; adversarial/break UNKNOWN: '
             'executed negative/malformed/denial + crash-replay controls against owner mechanism '
             'not established in bound source (no firing); prerequisite land/run adversarial suite '
             'proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R154': ['round2:409',
             154,
             2,
             'adversarial/break',
             'mistral',
             'row 154 variant B',
             'row-variant-B-adversarial',
             'exchange/worker.js',
             'exchange/worker.js',
             'policy_version',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'authorized serving probe + served-model attestation (no firing in this lane); exact '
             'model in matrix+register verified, listing != serving; adversarial/break UNKNOWN: '
             'executed negative/malformed/denial + crash-replay controls against owner mechanism '
             'not established in bound source (no firing); prerequisite land/run adversarial suite '
             'proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R155': ['round2:411',
             155,
             2,
             'adversarial/break',
             'cohere',
             'row 155 variant B',
             'row-variant-B-adversarial',
             'exchange/worker.js',
             'exchange/worker.js',
             'policy_version',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'authorized serving probe + served-model attestation (no firing in this lane); exact '
             'model in matrix+register verified, listing != serving; adversarial/break UNKNOWN: '
             'executed negative/malformed/denial + crash-replay controls against owner mechanism '
             'not established in bound source (no firing); prerequisite land/run adversarial suite '
             'proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R156': ['round2:413',
             156,
             2,
             'adversarial/break',
             'cloudflare',
             'row 156 variant B',
             'row-variant-B-adversarial',
             'exchange/worker.js',
             'exchange/worker.js',
             'policy_version',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'authorized serving probe + served-model attestation (no firing in this lane); exact '
             'model in matrix+register verified, listing != serving; candidate_patch '
             'corrupt/fragment as supplied (git apply --check fails), pinned unapplied; '
             'adversarial/break UNKNOWN: executed negative/malformed/denial + crash-replay '
             'controls against owner mechanism not established in bound source (no firing); '
             'prerequisite land/run adversarial suite proving fail-closed behaviour, or exact '
             'blocker above clears first'],
 'C2-R157': ['round2:415',
             157,
             2,
             'adversarial/break',
             'nvidia',
             'row 157 variant B',
             'row-variant-B-adversarial',
             'exchange/worker.js',
             'exchange/worker.js',
             'policy_version',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'authorized serving probe + served-model attestation (no firing in this lane); exact '
             'model in matrix+register verified, listing != serving; adversarial/break UNKNOWN: '
             'executed negative/malformed/denial + crash-replay controls against owner mechanism '
             'not established in bound source (no firing); prerequisite land/run adversarial suite '
             'proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R158': ['round2:417',
             158,
             2,
             'adversarial/break',
             'cloudflare',
             'row 158 variant B',
             'row-variant-B-adversarial',
             'exchange/worker.js',
             'exchange/worker.js',
             'policy_version',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'authorized serving probe + served-model attestation (no firing in this lane); exact '
             'model in matrix+register verified, listing != serving; adversarial/break UNKNOWN: '
             'executed negative/malformed/denial + crash-replay controls against owner mechanism '
             'not established in bound source (no firing); prerequisite land/run adversarial suite '
             'proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R159': ['round2:419',
             159,
             2,
             'adversarial/break',
             'ai-router',
             'row 159 variant B',
             'row-variant-B-adversarial',
             'exchange/worker.js',
             'exchange/worker.js',
             'policy_version',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'authorized serving probe + served-model attestation (no firing in this lane); exact '
             'model in matrix+register verified, listing != serving; adversarial/break UNKNOWN: '
             'executed negative/malformed/denial + crash-replay controls against owner mechanism '
             'not established in bound source (no firing); prerequisite land/run adversarial suite '
             'proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R160': ['round2:421',
             160,
             2,
             'adversarial/break',
             'openrouter',
             'row 160 variant B',
             'row-variant-B-adversarial',
             'exchange/worker.js',
             'exchange/worker.js',
             'policy_version',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'authorized serving probe + served-model attestation (no firing in this lane); '
             'matrix+register verified; content registry_id mismatches calls.csv (pinned); '
             'adversarial/break UNKNOWN: executed negative/malformed/denial + crash-replay '
             'controls against owner mechanism not established in bound source (no firing); '
             'prerequisite land/run adversarial suite proving fail-closed behaviour, or exact '
             'blocker above clears first'],
 'C2-R161': ['round2:423',
             161,
             2,
             'adversarial/break',
             'local',
             'row 161 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'apploop-wiring/indy-reads/run-dry.sh',
             'invocation',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'custody: TOKEN-DIR — integration = recovery+hash-pin or blocker/retire receipt; '
             'adversarial/break UNKNOWN: executed negative/malformed/denial + crash-replay '
             'controls against owner mechanism not established in bound source (no firing); '
             'prerequisite land/run adversarial suite proving fail-closed behaviour, or exact '
             'blocker above clears first'],
 'C2-R162': ['round2:425',
             162,
             2,
             'adversarial/break',
             'local',
             'row 162 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'apploop-wiring/indy-reads/run-dry.sh',
             'invocation',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'custody: TOKEN-DIR — integration = recovery+hash-pin or blocker/retire receipt; '
             'adversarial/break UNKNOWN: executed negative/malformed/denial + crash-replay '
             'controls against owner mechanism not established in bound source (no firing); '
             'prerequisite land/run adversarial suite proving fail-closed behaviour, or exact '
             'blocker above clears first'],
 'C2-R163': ['round2:427',
             163,
             2,
             'adversarial/break',
             'local',
             'row 163 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'nim-2000-2026-12-24/integration-ledger.csv',
             'C2-R163',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'custody: TOKEN-DIR — integration = recovery+hash-pin or blocker/retire receipt; '
             'adversarial/break UNKNOWN: executed negative/malformed/denial + crash-replay '
             'controls against owner mechanism not established in bound source (no firing); '
             'prerequisite land/run adversarial suite proving fail-closed behaviour, or exact '
             'blocker above clears first'],
 'C2-R164': ['round2:539',
             164,
             2,
             'adversarial/break',
             'full-send/wo-200/wo031-fixture',
             'row 164 variant B',
             'row-variant-B-adversarial',
             'full-send/wo-200/wo031-fixture/src/main.rs',
             'full-send/wo-200/wo031-fixture/src/main.rs',
             'staging',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; adversarial/break '
             'UNKNOWN: executed negative/malformed/denial + crash-replay controls against owner '
             'mechanism not established in bound source (no firing); prerequisite land/run '
             'adversarial suite proving fail-closed behaviour, or exact blocker above clears '
             'first'],
 'C2-R169': ['round2:549',
             169,
             2,
             'adversarial/break',
             'panopticon',
             'row 169 variant B',
             'row-variant-B-adversarial',
             'panopticon/round12-append.py',
             'panopticon/round12-append.py',
             'alternations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'git custody landing of non-git owner source + per-row acceptance suite + wired '
             'consumer (source present, acceptance UNKNOWN); adversarial/break UNKNOWN: executed '
             'negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite '
             'proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R181': ['round2:429',
             181,
             2,
             'adversarial/break',
             'router-core',
             'row 181 variant B',
             'row-variant-B-adversarial',
             'aggravated-98-wave2/louisiana-recovered/src/crates/router-core/src/decision.rs',
             'aggravated-98-wave2/louisiana-recovered/src/crates/router-core/src/decision.rs',
             'decision_digest',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'recover + hash-pin canonical owner source tree (top-level absent bounded; recovered '
             'copies identity unadjudicated) + Louisiana merge decision; adversarial/break '
             'UNKNOWN: executed negative/malformed/denial + crash-replay controls against owner '
             'mechanism not established in bound source (no firing); prerequisite land/run '
             'adversarial suite proving fail-closed behaviour, or exact blocker above clears '
             'first'],
 'C2-R182': ['round2:431',
             182,
             2,
             'adversarial/break',
             'router-capindex',
             'row 182 variant B',
             'row-variant-B-adversarial',
             'aggravated-98-wave2/louisiana-recovered/src/crates/router-capindex/src/lib.rs',
             'aggravated-98-wave2/louisiana-recovered/src/crates/router-capindex/src/lib.rs',
             'TypeExpr',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'recover + hash-pin canonical owner source tree (top-level absent bounded; recovered '
             'copies identity unadjudicated) + Louisiana merge decision; adversarial/break '
             'UNKNOWN: executed negative/malformed/denial + crash-replay controls against owner '
             'mechanism not established in bound source (no firing); prerequisite land/run '
             'adversarial suite proving fail-closed behaviour, or exact blocker above clears '
             'first'],
 'C2-R183': ['round2:433',
             183,
             2,
             'adversarial/break',
             'router-compose',
             'row 183 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'nim-2000-2026-12-24/integration-ledger.csv',
             'C2-R183',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'custody: PATH-UNRESOLVED — integration = recovery+hash-pin or blocker/retire '
             'receipt; adversarial/break UNKNOWN: executed negative/malformed/denial + '
             'crash-replay controls against owner mechanism not established in bound source (no '
             'firing); prerequisite land/run adversarial suite proving fail-closed behaviour, or '
             'exact blocker above clears first'],
 'C2-R184': ['round2:435',
             184,
             2,
             'adversarial/break',
             'babel',
             'row 184 variant B',
             'row-variant-B-adversarial',
             'babel/src/checker.rs',
             'babel/src/checker.rs',
             'CheckResult',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; adversarial/break '
             'UNKNOWN: executed negative/malformed/denial + crash-replay controls against owner '
             'mechanism not established in bound source (no firing); prerequisite land/run '
             'adversarial suite proving fail-closed behaviour, or exact blocker above clears '
             'first'],
 'C2-R185': ['round2:437',
             185,
             2,
             'adversarial/break',
             'graphapp',
             'row 185 variant B',
             'row-variant-B-adversarial',
             'aggravated-98-wave2/louisiana-recovered/src/crates/graphapp/src/runtime.rs',
             'aggravated-98-wave2/louisiana-recovered/src/crates/graphapp/src/runtime.rs',
             'DZIG_MAX_BATCH_PER_MILLE',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; adversarial/break '
             'UNKNOWN: executed negative/malformed/denial + crash-replay controls against owner '
             'mechanism not established in bound source (no firing); prerequisite land/run '
             'adversarial suite proving fail-closed behaviour, or exact blocker above clears '
             'first'],
 'C2-R186': ['round2:439',
             186,
             2,
             'adversarial/break',
             'graphapp',
             'row 186 variant B',
             'row-variant-B-adversarial',
             'aggravated-98-wave2/louisiana-recovered/src/crates/graphapp/src/kernels.rs',
             'aggravated-98-wave2/louisiana-recovered/src/crates/graphapp/src/kernels.rs',
             'PARALLEL_MIN_EDGES',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; adversarial/break '
             'UNKNOWN: executed negative/malformed/denial + crash-replay controls against owner '
             'mechanism not established in bound source (no firing); prerequisite land/run '
             'adversarial suite proving fail-closed behaviour, or exact blocker above clears '
             'first'],
 'C2-R187': ['round2:509',
             187,
             2,
             'adversarial/break',
             'graphapp',
             'row 187 variant B',
             'row-variant-B-adversarial',
             'aggravated-98-wave2/louisiana-recovered/src/crates/graphapp/src/merge.rs',
             'aggravated-98-wave2/louisiana-recovered/src/crates/graphapp/src/merge.rs',
             'PropositionContext',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; adversarial/break '
             'UNKNOWN: executed negative/malformed/denial + crash-replay controls against owner '
             'mechanism not established in bound source (no firing); prerequisite land/run '
             'adversarial suite proving fail-closed behaviour, or exact blocker above clears '
             'first'],
 'C2-R188': ['round2:441',
             188,
             2,
             'adversarial/break',
             'lowland',
             'row 188 variant B',
             'row-variant-B-adversarial',
             'aggravated-98-wave2/louisiana-recovered/src/crates/lowland/src/claim.rs',
             'aggravated-98-wave2/louisiana-recovered/src/crates/lowland/src/claim.rs',
             'validate_claim',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; adversarial/break '
             'UNKNOWN: executed negative/malformed/denial + crash-replay controls against owner '
             'mechanism not established in bound source (no firing); prerequisite land/run '
             'adversarial suite proving fail-closed behaviour, or exact blocker above clears '
             'first'],
 'C2-R189': ['round2:443',
             189,
             2,
             'adversarial/break',
             'luci2ota-bin',
             'row 189 variant B',
             'row-variant-B-adversarial',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-bin/src/store.rs',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-bin/src/store.rs',
             'SqliteStore',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs '
             'OPERATION-LOUISIANA) + git custody landing; adversarial/break UNKNOWN: executed '
             'negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite '
             'proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R191': ['round2:445',
             191,
             2,
             'adversarial/break',
             'luci2ota-core',
             'row 191 variant B',
             'row-variant-B-adversarial',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-core/src/evidence.rs',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-core/src/evidence.rs',
             'EVIDENCE_SIG_DOMAIN',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs '
             'OPERATION-LOUISIANA) + git custody landing; adversarial/break UNKNOWN: executed '
             'negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite '
             'proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R194': ['round2:551',
             194,
             2,
             'adversarial/break',
             'luci2ota-layer4',
             'row 194 variant B',
             'row-variant-B-adversarial',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer4/src/docforge.rs',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer4/src/docforge.rs',
             'parse_numbered_heading',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs '
             'OPERATION-LOUISIANA) + git custody landing; adversarial/break UNKNOWN: executed '
             'negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite '
             'proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R195': ['round2:447',
             195,
             2,
             'adversarial/break',
             'full-send/projects/krampus-chimney/chimney-etl',
             'row 195 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/.tmp/b8-recon/app/pt-coin/src/lib.rs',
             'inputs',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; adversarial/break '
             'UNKNOWN: executed negative/malformed/denial + crash-replay controls against owner '
             'mechanism not established in bound source (no firing); prerequisite land/run '
             'adversarial suite proving fail-closed behaviour, or exact blocker above clears '
             'first'],
 'C2-R196': ['round2:449',
             196,
             2,
             'adversarial/break',
             'chimney-etl/etl-exchange + organelle-core-adapter',
             'row 196 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/krampus-chimney/chimney-etl/etl-exchange/src/lib.rs',
             'exchange',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; adversarial/break '
             'UNKNOWN: executed negative/malformed/denial + crash-replay controls against owner '
             'mechanism not established in bound source (no firing); prerequisite land/run '
             'adversarial suite proving fail-closed behaviour, or exact blocker above clears '
             'first'],
 'C2-R197': ['round2:451',
             197,
             2,
             'adversarial/break',
             'chimney-etl/etl-retrieve',
             'row 197 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/krampus-chimney/chimney-etl/etl-retrieve/src/lib.rs',
             'load_vec_extension',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'placeholder diff not merged; adversarial/break UNKNOWN: executed '
             'negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite '
             'proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R198': ['round2:453',
             198,
             2,
             'adversarial/break',
             'chimney-etl',
             'row 198 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/krampus-chimney/chimney-etl/etl-guard/src/lib.rs',
             'integration',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; adversarial/break '
             'UNKNOWN: executed negative/malformed/denial + crash-replay controls against owner '
             'mechanism not established in bound source (no firing); prerequisite land/run '
             'adversarial suite proving fail-closed behaviour, or exact blocker above clears '
             'first'],
 'C2-R199': ['round2:455',
             199,
             2,
             'adversarial/break',
             'chimney-etl',
             'row 199 variant B',
             'row-variant-B-adversarial',
             'full-send/projects/krampus-chimney/chimney-etl/etl-load-embeddings/src/arrow_rows.rs',
             'full-send/projects/krampus-chimney/chimney-etl/etl-load-embeddings/src/arrow_rows.rs',
             'embedding_rows',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'authorized live embed serving probe for cf-embed/nv-embed/fb-embed + '
             'lane-equivalence acceptance (no firing in this lane); source present in '
             'krampus-chimney git, interchangeability DISPROVEN on supplied snippets, listing != '
             'serving; adversarial/break UNKNOWN: executed negative/malformed/denial + '
             'crash-replay controls against owner mechanism not established in bound source (no '
             'firing); prerequisite land/run adversarial suite proving fail-closed behaviour, or '
             'exact blocker above clears first'],
 'C2-R200': ['round2:457',
             200,
             2,
             'adversarial/break',
             'chimney-etl',
             'row 200 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/krampus-chimney/chimney-etl/etl-duck/src/lib.rs',
             'etl_duck_error_suggestion_present',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; adversarial/break '
             'UNKNOWN: executed negative/malformed/denial + crash-replay controls against owner '
             'mechanism not established in bound source (no firing); prerequisite land/run '
             'adversarial suite proving fail-closed behaviour, or exact blocker above clears '
             'first'],
 'C2-R201': ['round2:459',
             201,
             2,
             'adversarial/break',
             'chimney-etl',
             'row 201 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/krampus-chimney/chimney-etl/chimney/src/main.rs',
             'Commands',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'recover + hash-pin canonical owner source tree (top-level absent bounded; copies '
             'elsewhere identity unadjudicated); adversarial/break UNKNOWN: executed '
             'negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite '
             'proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R202': ['round2:461',
             202,
             2,
             'adversarial/break',
             'polymath-factory/work-r1/exchange-rs-probe',
             'row 202 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'polymath-factory/work-r1/exchange-rs-probe/exchange-core/src/lib.rs',
             'inference',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; adversarial/break '
             'UNKNOWN: executed negative/malformed/denial + crash-replay controls against owner '
             'mechanism not established in bound source (no firing); prerequisite land/run '
             'adversarial suite proving fail-closed behaviour, or exact blocker above clears '
             'first'],
 'C2-R203': ['round2:463',
             203,
             2,
             'adversarial/break',
             'polymath-factory/work-r1/organeyes',
             'row 203 variant B',
             'row-variant-B-adversarial',
             'polymath-factory/work-r1/organeyes/dispatch.py',
             'polymath-factory/work-r1/organeyes/dispatch.py',
             'parse_prereqs',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; adversarial/break '
             'UNKNOWN: executed negative/malformed/denial + crash-replay controls against owner '
             'mechanism not established in bound source (no firing); prerequisite land/run '
             'adversarial suite proving fail-closed behaviour, or exact blocker above clears '
             'first'],
 'C2-R204': ['round2:465',
             204,
             2,
             'adversarial/break',
             'polymath-factory/work-r1/organeyes-oneshot (+ organeyes/src)',
             'row 204 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'polymath-factory/work-r1/organeyes-oneshot/src/main.rs',
             'analytics',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; adversarial/break '
             'UNKNOWN: executed negative/malformed/denial + crash-replay controls against owner '
             'mechanism not established in bound source (no firing); prerequisite land/run '
             'adversarial suite proving fail-closed behaviour, or exact blocker above clears '
             'first'],
 'C2-R205': ['round2:467',
             205,
             2,
             'adversarial/break',
             'full-throttle/ontology',
             'row 205 variant B',
             'row-variant-B-adversarial',
             'full-throttle/ontology/slot4-contracts/validate.py',
             'full-throttle/ontology/slot4-contracts/validate.py',
             'check_membership_one_active_per_pair',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'operator gate: Zack: key/ontology/personal-data decision — integration = decision '
             'packet + independent work around gate; adversarial/break UNKNOWN: executed '
             'negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite '
             'proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R206': ['round2:469',
             206,
             2,
             'adversarial/break',
             'full-throttle/recursive-repr',
             'row 206 variant B',
             'row-variant-B-adversarial',
             'full-throttle/recursive-repr/src/lib.rs',
             'full-throttle/recursive-repr/src/lib.rs',
             'ProjectedPattern',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'git custody landing of non-git owner source + per-row acceptance suite + wired '
             'consumer (source present, acceptance UNKNOWN); adversarial/break UNKNOWN: executed '
             'negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite '
             'proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R207': ['round2:471',
             207,
             2,
             'adversarial/break',
             'full-throttle/micrographs',
             'row 207 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-throttle/micrographs/src/main.rs',
             'EdgeList',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'git custody landing of non-git owner source + per-row acceptance suite + wired '
             'consumer (source present, acceptance UNKNOWN); adversarial/break UNKNOWN: executed '
             'negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite '
             'proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R208': ['round2:473',
             208,
             2,
             'adversarial/break',
             'full-throttle/muse-run',
             'row 208 variant B',
             'row-variant-B-adversarial',
             'full-throttle/muse-run/extract.py',
             'full-throttle/muse-run/extract.py',
             'tokens',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'git custody landing of non-git owner source + per-row acceptance suite + wired '
             'consumer (source present, acceptance UNKNOWN); adversarial/break UNKNOWN: executed '
             'negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite '
             'proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R209': ['round2:475',
             209,
             2,
             'adversarial/break',
             'full-throttle/hypertimeline',
             'row 209 variant B',
             'row-variant-B-adversarial',
             'full-throttle/hypertimeline/slot3b_dryrun.py',
             'full-throttle/hypertimeline/slot3b_dryrun.py',
             'top_anchors',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'git custody landing of non-git owner source + per-row acceptance suite + wired '
             'consumer (source present, acceptance UNKNOWN); adversarial/break UNKNOWN: executed '
             'negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite '
             'proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R210': ['round2:477',
             210,
             2,
             'adversarial/break',
             'full-throttle/retrieval-causal-work',
             'row 210 variant B',
             'row-variant-B-adversarial',
             'full-throttle/retrieval-causal-work/benchmark.py',
             'full-throttle/retrieval-causal-work/benchmark.py',
             'hybrid_rank',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'git custody landing of non-git owner source + per-row acceptance suite + wired '
             'consumer (source present, acceptance UNKNOWN); adversarial/break UNKNOWN: executed '
             'negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite '
             'proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R211': ['round2:479',
             211,
             2,
             'adversarial/break',
             'full-throttle/not-chaos-data',
             'row 211 variant B',
             'row-variant-B-adversarial',
             'full-throttle/not-chaos-data/pipeline.py',
             'full-throttle/not-chaos-data/pipeline.py',
             'build_graph',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'git custody landing of non-git owner source + per-row acceptance suite + wired '
             'consumer (source present, acceptance UNKNOWN); adversarial/break UNKNOWN: executed '
             'negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite '
             'proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R212': ['round2:553',
             212,
             2,
             'adversarial/break',
             'full-throttle/ledger-repair',
             'row 212 variant B',
             'row-variant-B-adversarial',
             'full-throttle/ledger-repair/swap.py',
             'full-throttle/ledger-repair/swap.py',
             'EXPECTED_TORN_LINES',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'git custody landing of non-git owner source + per-row acceptance suite + wired '
             'consumer (source present, acceptance UNKNOWN); adversarial/break UNKNOWN: executed '
             'negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite '
             'proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R213': ['round2:555',
             213,
             2,
             'adversarial/break',
             'full-throttle/attack-battery-2',
             'row 213 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-throttle/attack-battery-2/scripts/leakage_check.py',
             'selftest',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'git custody landing of non-git owner source + per-row acceptance suite + wired '
             'consumer (source present, acceptance UNKNOWN); adversarial/break UNKNOWN: executed '
             'negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite '
             'proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R214': ['round2:557',
             214,
             2,
             'adversarial/break',
             'full-send (root + tools/)',
             'row 214 variant B',
             'row-variant-B-adversarial',
             'full-send/brief-lint.sh',
             'full-send/brief-lint.sh',
             'deterministic',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; adversarial/break '
             'UNKNOWN: executed negative/malformed/denial + crash-replay controls against owner '
             'mechanism not established in bound source (no firing); prerequisite land/run '
             'adversarial suite proving fail-closed behaviour, or exact blocker above clears '
             'first'],
 'C2-R215': ['round2:559',
             215,
             2,
             'adversarial/break',
             'full-send/wo-200',
             'row 215 variant B',
             'row-variant-B-adversarial',
             'full-send/wo-200/hash-tool/src/main.rs',
             'full-send/wo-200/hash-tool/src/main.rs',
             'sha256',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence '
             'tree != verified; adversarial/break UNKNOWN: executed negative/malformed/denial + '
             'crash-replay controls against owner mechanism not established in bound source (no '
             'firing); prerequisite land/run adversarial suite proving fail-closed behaviour, or '
             'exact blocker above clears first'],
 'C2-R216': ['round2:561',
             216,
             2,
             'adversarial/break',
             'full-send/projects/krampus-chimney/krampus-express/krx-scheduler',
             'row 216 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/.tmp/b8-recon/app/pt-coin/src/lib.rs',
             'inputs',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; adversarial/break '
             'UNKNOWN: executed negative/malformed/denial + crash-replay controls against owner '
             'mechanism not established in bound source (no firing); prerequisite land/run '
             'adversarial suite proving fail-closed behaviour, or exact blocker above clears '
             'first'],
 'C2-R217': ['round2:481',
             217,
             2,
             'adversarial/break',
             'polymath-factory',
             'row 217 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'polymath-factory/diff-pagerank/src/lib.rs',
             'dangling_count',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; adversarial/break '
             'UNKNOWN: executed negative/malformed/denial + crash-replay controls against owner '
             'mechanism not established in bound source (no firing); prerequisite land/run '
             'adversarial suite proving fail-closed behaviour, or exact blocker above clears '
             'first'],
 'C2-R235': ['round2:483',
             235,
             2,
             'adversarial/break',
             'compute (root)',
             'row 235 variant B',
             'row-variant-B-adversarial',
             'compute/burn.py',
             'compute/burn.py',
             '_shadow_quota_observation',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; adversarial/break '
             'UNKNOWN: executed negative/malformed/denial + crash-replay controls against owner '
             'mechanism not established in bound source (no firing); prerequisite land/run '
             'adversarial suite proving fail-closed behaviour, or exact blocker above clears '
             'first'],
 'C2-R252': ['round2:485',
             252,
             2,
             'adversarial/break',
             'compute/pipeline',
             'row 252 variant B',
             'row-variant-B-adversarial',
             'compute/pipeline/live_adapters.py',
             'compute/pipeline/live_adapters.py',
             'DeepSeekDirectAdapter',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; adversarial/break '
             'UNKNOWN: executed negative/malformed/denial + crash-replay controls against owner '
             'mechanism not established in bound source (no firing); prerequisite land/run '
             'adversarial suite proving fail-closed behaviour, or exact blocker above clears '
             'first'],
 'C2-R253': ['round2:487',
             253,
             2,
             'adversarial/break',
             'compute/twotier',
             'row 253 variant B',
             'row-variant-B-adversarial',
             'compute/twotier/src/lib.rs',
             'compute/twotier/src/lib.rs',
             'TASK_CLASS_REASONING',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; adversarial/break '
             'UNKNOWN: executed negative/malformed/denial + crash-replay controls against owner '
             'mechanism not established in bound source (no firing); prerequisite land/run '
             'adversarial suite proving fail-closed behaviour, or exact blocker above clears '
             'first'],
 'C2-R254': ['round2:489',
             254,
             2,
             'adversarial/break',
             'compute/etl-scaffold',
             'row 254 variant B',
             'row-variant-B-adversarial',
             'compute/etl-scaffold/krx-etl/src/lib.rs',
             'compute/etl-scaffold/krx-etl/src/lib.rs',
             'ETL_PIPELINE_VERSION',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; adversarial/break '
             'UNKNOWN: executed negative/malformed/denial + crash-replay controls against owner '
             'mechanism not established in bound source (no firing); prerequisite land/run '
             'adversarial suite proving fail-closed behaviour, or exact blocker above clears '
             'first'],
 'C2-R270': ['round2:491',
             270,
             2,
             'adversarial/break',
             'factory-takeover/scratch-repair/as-found',
             'row 270 variant B',
             'row-variant-B-adversarial',
             'factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-spine/src/lib.rs',
             'factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-spine/src/lib.rs',
             'enumerate_assertions',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence '
             'tree != verified; adversarial/break UNKNOWN: executed negative/malformed/denial + '
             'crash-replay controls against owner mechanism not established in bound source (no '
             'firing); prerequisite land/run adversarial suite proving fail-closed behaviour, or '
             'exact blocker above clears first'],
 'C2-R271': ['round2:493',
             271,
             2,
             'adversarial/break',
             'factory-takeover/scratch-repair/as-found',
             'row 271 variant B',
             'row-variant-B-adversarial',
             'factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-rail/src/lib.rs',
             'factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-rail/src/lib.rs',
             'fingerprint',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence '
             'tree != verified; adversarial/break UNKNOWN: executed negative/malformed/denial + '
             'crash-replay controls against owner mechanism not established in bound source (no '
             'firing); prerequisite land/run adversarial suite proving fail-closed behaviour, or '
             'exact blocker above clears first'],
 'C2-R272': ['round2:495',
             272,
             2,
             'adversarial/break',
             'factory-takeover/scratch-repair/as-found',
             'row 272 variant B',
             'row-variant-B-adversarial',
             'factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-mcp/src/lib.rs',
             'factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-mcp/src/lib.rs',
             'projection',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence '
             'tree != verified; adversarial/break UNKNOWN: executed negative/malformed/denial + '
             'crash-replay controls against owner mechanism not established in bound source (no '
             'firing); prerequisite land/run adversarial suite proving fail-closed behaviour, or '
             'exact blocker above clears first'],
 'C2-R273': ['round2:497',
             273,
             2,
             'adversarial/break',
             'factory-takeover/scratch-repair/as-found',
             'row 273 variant B',
             'row-variant-B-adversarial',
             'factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-backfill/src/lib.rs',
             'factory-takeover-2026-11-24/scratch-repair/as-found/crates/mneme-backfill/src/lib.rs',
             'Reconciliation',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence '
             'tree != verified; adversarial/break UNKNOWN: executed negative/malformed/denial + '
             'crash-replay controls against owner mechanism not established in bound source (no '
             'firing); prerequisite land/run adversarial suite proving fail-closed behaviour, or '
             'exact blocker above clears first'],
 'C2-R274': ['round2:499',
             274,
             2,
             'adversarial/break',
             'factory-takeover/before-mcp',
             'row 274 variant B',
             'row-variant-B-adversarial',
             'factory-takeover-2026-11-24/before-mcp/receipt.server.py',
             'factory-takeover-2026-11-24/before-mcp/receipt.server.py',
             'verify',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'operator gate: Zack: key/ontology/personal-data decision — integration = decision '
             'packet + independent work around gate; adversarial/break UNKNOWN: executed '
             'negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite '
             'proving fail-closed behaviour, or exact blocker above clears first']}

def check(row_override=None, anchor_override=None):
    errs=[]; checks=0
    led=list(csv.DictReader(open(BASE/"integration-ledger.csv")))
    by={r["call_id"]:r for r in led}
    r2_p={int(p["id"]):p for p in map(json.loads,open(W/"round2-prompt-pack/prompts.jsonl"))}
    r2_q={int(q["id"]):q for q in map(json.loads,open(W/"round2-prompt-pack/quarantine/results.jsonl"))}
    att=[json.loads(l) for l in open(BASE/"firing-attempts.jsonl")]
    chunk=[a for a in att if 1798205554 <= float(a["ts"]) <= 1798208254]
    usable=[a for a in chunk if str(a["usable"])=="True"]
    checks+=10
    if len(T)!=147: errs.append(f"table={len(T)} != 147")
    if Counter(v[10] for v in T.values())!=Counter({"integrated-blocker-receipt":75,"keep:integrated-blocker-receipt":39,"keep:integrated":33}):
        errs.append(f"disposition split {Counter(v[10] for v in T.values())}")
    if Counter(v[2] for v in T.values())!=Counter({1:72,2:75}): errs.append("cycle split")
    if {a["call_id"] for a in usable}!={k for k in T}: errs.append("chunk usable call_ids != table")
    if len(chunk)!=157 or Counter(a["phase"] for a in chunk)!=Counter({"round2":157}): errs.append("chunk != 157 round2")
    if sorted(a["call_id"] for a in chunk if str(a["usable"])!="True")!=sorted(["C1-R155","C1-R158","C1-R181","C2-R168","C2-R165","C2-R166","C2-R167","C1-R167","C1-R168","C1-R169"]):
        errs.append("chunk non-usable set mismatch")
    if len(att)<1477 or len(r2_q)<561: errs.append(f"denominator shrank att={len(att)} r2_q={len(r2_q)}")
    if len(led)!=2000: errs.append(f"ledger slots={len(led)} != 2000")
    receipts=(W/"compute/lane-c-receipts/RECEIPTS-round2-new147.md").read_text(errors="ignore")
    for cid,(src,row,cycle,angle,owner,ref,block,sp,af,anchor,disp,adj,blocker) in sorted(T.items()):
        slot=by.get(cid); checks+=1
        if not slot: errs.append(f"{cid} not in ledger"); continue
        erow=row_override if (row_override and cid==sorted(T)[0]) else row
        i=int(src.split(":")[1]); p,q=r2_p.get(i),r2_q.get(i)
        if not p or not q: errs.append(f"{cid} {src} missing prompt/result"); continue
        tail=q["content"][q["content"].rfind("VERDICT"):] if "VERDICT" in q["content"] else ""
        allowed={disp[5:]} if disp.startswith("keep:") else {disp,"queued-existing"}
        checks_list=[("ledger source_job",slot["source_job"]==src),
            ("ledger row/cycle/angle/owner",int(slot["row"])==row and int(slot["cycle"])==cycle and slot["angle"]==angle and slot["owner"]==owner),
            ("prompt sha",hashlib.sha256(p["prompt"].encode()).hexdigest()==p["sha256"]==q["prompt_sha256"]),
            ("prompt ref/block/source_path",p["ref"]==ref and ref==f"row {erow} variant {'A' if cycle==1 else 'B'}" and p["block"]==block and p["source_path"]==sp),
            ("prompt owner/ref in text",f"Reference: {ref}" in p["prompt"] and (f"Crate or owner: {owner}" in p["prompt"] or f"Crate or owner: {owner.split(chr(47))[-1]}" in p["prompt"])),
            ("usable/ok/stop",q["status"]=="ok" and q["finish_reason"]=="stop" and str(q.get("usable"))=="True" and len(q["content"])>1000),
            ("model exact",q["model_requested"]=="nvidia/nemotron-3.5-super-vl-120b-a12b" and q["served_model"]=="private/nvidia/nemotron-3.5-super-120b-a12b"),
            ("ledger model pre/post",slot["model"] in ("qwen/qwen4-35b-a3b","nvidia/nemotron-3.5-super-vl-120b-a12b")),
            ("6 sections",all(re.search(rf"\b{h}\b",q["content"]) for h in ["AUDIT","DESIGN","CODE","TEST","ADVERSARIAL","VERDICT"])),
            ("verdict UNKNOWN tail","UNKNOWN" in tail[:800]),
            ("receipts row",cid in receipts and src in receipts),
            ("ledger status",slot["status"] in allowed),
            ("blocker non-empty",bool(blocker.strip()))]
        if disp.startswith("keep:"):
            art=slot["integration_artifact"].split(" + ")[0].split(" sha256=")[0].strip()
            commit_ok=any(subprocess.run(["git","-C",str(W/repo),"cat-file","-e",slot["commit"]+"^{commit}"],capture_output=True).returncode==0
                          for repo in ("compute","organelles","manualforge"))
            checks_list+=[("keep artifact exists",(W/art).exists()),
                          ("keep test_result",bool(slot["test_result"].strip())),
                          ("keep commit exists",commit_ok),
                          ("keep adjudication",slot["adjudication"]==adj),
                          ("keep blocker",slot["blocker"]==blocker)]
        elif slot["status"]==disp:
            checks_list+=[("post adjudication",slot["adjudication"]==adj),
                          ("post blocker",slot["blocker"]==blocker),
                          ("post artifact/test/commit",bool(slot["integration_artifact"].strip() and slot["test_result"].strip() and slot["commit"].strip()))]
        for nm,ok in checks_list:
            checks+=1
            if not ok: errs.append(f"{cid} {src} binding: {nm}")
        a2=anchor_override if (anchor_override and cid==sorted(T)[0]) else anchor
        checks+=1
        ap=W/af
        if not ap.exists() or a2.lower() not in ap.read_text(errors="ignore").lower():
            errs.append(f"{cid} anchor missing: {a2!r} in {af}")
    return checks,errs
if __name__=="__main__":
    if "--self-test" in sys.argv:
        _,e1=check(row_override=999)
        _,e2=check(anchor_override="ANCHOR_THAT_DOES_NOT_EXIST_XYZ")
        assert any("prompt ref" in e for e in e1),e1
        assert any("anchor missing" in e for e in e2),e2
        print("self-test PASS: permuted row binding and bogus anchor both detected")
    checks,errs=check()
    print(f"slots=147 (round2 new usable) dispositions={dict(Counter(v[10] for v in T.values()))} cycles={dict(Counter(v[2] for v in T.values()))}")
    print(f"checks={checks} errors={len(errs)}")
    for e in errs: print("ERR",e)
    sys.exit(1 if errs else 0)
