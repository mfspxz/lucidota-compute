#!/usr/bin/env python3
"""Chunk129 integration probe: generated54 + refire2 + round2 73 usable.
No firing. Rechecked 2026-12-25: chunk 12:46:38Z-13:31:41Z attempts=130
usable=129 (generated 54 + refire 2 + round2 73) error=1 (GEN-C7-R201,
remains queued-generated for refire lane) rate_limited=0 (FIRING-PROGRESS.md
+ firing-attempts.jsonl recomputed). At dispatch ledger: 38 already
integrated/blocker-receipt (6 integrated + 32 blocker, C1 seed-based;
rechecked binding/anchor/artifact/commit, status kept, model corrected),
91 not integrated (queued-generated 42 + queued-generated-custody 12 +
queued-existing 35 + error-refire 2). Binding per slot: ledger
source_job/row/cycle/angle/owner, prompt sha256 recomputed == result
prompt_sha256 (+ generated index sha), prompt row/name/linkage/source_path
pins, usable/ok/stop, model requested nvidia/nemotron-3.5-super-vl-120b-a12b
served private/nvidia/nemotron-3.5-super-120b-a12b (pinned exact), 6
sections, UNKNOWN in verdict tail (118 explicit VERDICT-UNKNOWN + 10
UNKNOWN-in-tail + C7-R118 header-echo then UNKNOWN; no PROVEN adopted).
Adjudication vs bound/full source: 91 new = 5 integrated/DISPROVEN
(C2-R117/118/119/121/122 source present + auth/test anchors, linkage/
custody claim DISPROVEN, residual in blocker column) + 86
UNKNOWN/integrated-blocker-receipt (angle mechanism not established in
bound source; anchor presence != adversarial/E2E/acceptance proof; exact
prerequisite = prefilled/special/same-row exact blocker base, generic
custody/seed-permutation tails excluded, plus angle suffix). 38 keep:
new canonical output UNKNOWN does not overturn prior integrated/blocker
(source anchor + artifact + commit re-verified). Text-only is not done:
this probe + receipt + commit are the artifact; blocker-receipt is not
angle closure. RAM available <800MB at lane start: no cargo run.
Usage: probe_generated54_refire2_round2_73.py [--self-test]
"""
import csv, hashlib, json, re, subprocess, sys
from collections import Counter
from pathlib import Path
W = Path.home() / "workspace"
BASE = W / "nim-2000-2026-12-24"
# cid -> [phase,src,row,cycle,angle,owner,name,linkage,source_path,anchor_file,anchor,disposition,adjudication,blocker]
T = {'C1-R103': ['round2',
             'round2:318',
             103,
             1,
             'reverify+fix',
             'nvidia-nim',
             'row 103 variant A',
             'row-variant-A-reverify-wire',
             'exchange/worker.js',
             'exchange/worker.js',
             'pruneHealthObservations',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized NIM serving probe + served-model attestation for nano-omni '
             '(firing lane owns, this lane no firing); true P203'],
 'C1-R116': ['round2',
             'round2:332',
             116,
             1,
             'reverify+fix',
             'github-actions',
             'row 116 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R116',
             'keep:integrated',
             'DISPROVEN',
             'SCOUT v2 source in little-people/v2 (linkage EXTERNAL DISPROVEN); live deploy UNKNOWN not '
             'probed; true P273; seed permutation corrected: seeded Pnnn!=row; adjudicated TRUE row output '
             'vs source; canonical round2 C1 fire still firing-lane'],
 'C1-R117': ['round2',
             'round2:334',
             117,
             1,
             'reverify+fix',
             'replit',
             'row 117 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R117',
             'keep:integrated',
             'DISPROVEN',
             'HERALD v2 source in little-people/v2 (linkage EXTERNAL DISPROVEN); live deploy UNKNOWN not '
             'probed; true P274; seed permutation corrected: seeded Pnnn!=row; adjudicated TRUE row output '
             'vs source; canonical round2 C1 fire still firing-lane'],
 'C1-R118': ['round2',
             'round2:336',
             118,
             1,
             'reverify+fix',
             'huggingface',
             'row 118 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'black-box/forge/page-ledger/page_ledger.rs',
             'Deterministic',
             'keep:integrated',
             'DISPROVEN',
             'FORGE v2 source in little-people/v2 (linkage EXTERNAL DISPROVEN); live deploy UNKNOWN not '
             'probed; true P244; seed permutation corrected: seeded Pnnn!=row; adjudicated TRUE row output '
             'vs source; canonical round2 C1 fire still firing-lane'],
 'C1-R119': ['round2',
             'round2:338',
             119,
             1,
             'reverify+fix',
             'deno',
             'row 119 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R119',
             'keep:integrated',
             'DISPROVEN',
             'TIDE v2 source in little-people/v2 (linkage EXTERNAL DISPROVEN); live deploy UNKNOWN not '
             'probed; true P275; seed permutation corrected: seeded Pnnn!=row; adjudicated TRUE row output '
             'vs source; canonical round2 C1 fire still firing-lane'],
 'C1-R120': ['round2',
             'round2:340',
             120,
             1,
             'reverify+fix',
             'local',
             'row 120 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'palantour-read/pt-oracle-audit/lanes/lane-d/pt-oracle/src/lib.rs',
             'test_byte_span_out_of_bounds',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: recover + hash-pin PALANTOUR repomix pack (only REPOMIX-READ paste in '
             'custody); true P276'],
 'C1-R121': ['round2',
             'round2:342',
             121,
             1,
             'reverify+fix',
             'local',
             'row 121 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'wreck/wreck-canon/src/lib.rs',
             'policy_derives_from_canon',
             'keep:integrated',
             'UNKNOWN',
             'true P277; seed permutation corrected: seeded Pnnn!=row; adjudicated TRUE row output vs '
             'source; canonical round2 C1 fire still firing-lane'],
 'C1-R122': ['round2',
             'round2:344',
             122,
             1,
             'reverify+fix',
             'local',
             'row 122 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'palantour-read/pt-oracle-audit/lanes/lane-d/pt-oracle/src/lib.rs',
             'test_byte_span_out_of_bounds',
             'keep:integrated',
             'DISPROVEN',
             'true P123 BLOCKED source-absent DISPROVEN locally; seed permutation corrected: seeded '
             'Pnnn!=row; adjudicated TRUE row output vs source; canonical round2 C1 fire still firing-lane'],
 'C1-R123': ['round2',
             'round2:346',
             123,
             1,
             'reverify+fix',
             'local',
             'row 123 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-core/src/lib.rs',
             'hash_bytes',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of span-recovered pt-core source + per-row acceptance '
             'suite + wired consumer (source present non-git, prior repomix-only blocker DISPROVEN); true '
             'P099'],
 'C1-R124': ['round2',
             'round2:348',
             124,
             1,
             'reverify+fix',
             'local',
             'row 124 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-ledger/src/lib.rs',
             'checkpoint_tamper_detected',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of span-recovered pt-ledger source + per-row '
             'acceptance suite + wired consumer (source present non-git, prior repomix-only blocker '
             'DISPROVEN); true P050'],
 'C1-R125': ['round2',
             'round2:350',
             125,
             1,
             'reverify+fix',
             'local',
             'row 125 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-absurd/src/lib.rs',
             'test_dedup_key_content_addressed',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of span-recovered pt-absurd source + per-row '
             'acceptance suite + wired consumer (source present non-git, prior repomix-only blocker '
             'DISPROVEN); true P278'],
 'C1-R126': ['round2',
             'round2:352',
             126,
             1,
             'reverify+fix',
             'local',
             'row 126 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-oracle/src/lib.rs',
             'test_byte_span_out_of_bounds',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of span-recovered pt source + per-row acceptance suite '
             '+ wired consumer (source present non-git, acceptance UNKNOWN); true P165 seed permutation '
             'corrected'],
 'C1-R127': ['round2',
             'round2:354',
             127,
             1,
             'reverify+fix',
             'local',
             'row 127 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-percyphon/src/lib.rs',
             'deterministic',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of span-recovered pt source + per-row acceptance suite '
             '+ wired consumer (source present non-git, acceptance UNKNOWN); true P051 seed permutation '
             'corrected'],
 'C1-R128': ['round2',
             'round2:356',
             128,
             1,
             'reverify+fix',
             'local',
             'row 128 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-decent/src/lib.rs',
             'test_verify_rejects_bad_sig',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of span-recovered pt source + per-row acceptance suite '
             '+ wired consumer (source present non-git, acceptance UNKNOWN); true P279 seed permutation '
             'corrected'],
 'C1-R129': ['round2',
             'round2:358',
             129,
             1,
             'reverify+fix',
             'local',
             'row 129 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-coin/src/lib.rs',
             'aggregated_range_proof_rejects_tampered_commitment',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of span-recovered pt source + per-row acceptance suite '
             '+ wired consumer (source present non-git, acceptance UNKNOWN); true P052 seed permutation '
             'corrected'],
 'C1-R130': ['round2',
             'round2:360',
             130,
             1,
             'reverify+fix',
             'local',
             'row 130 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-semantic/src/lib.rs',
             'COLLECTED_RESEARCH',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of span-recovered pt source + per-row acceptance suite '
             '+ wired consumer (source present non-git, acceptance UNKNOWN); true P053 seed permutation '
             'corrected'],
 'C1-R131': ['round2',
             'round2:362',
             131,
             1,
             'reverify+fix',
             'local',
             'row 131 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-ghost/src/lib.rs',
             'construction',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of span-recovered pt source + per-row acceptance suite '
             '+ wired consumer (source present non-git, acceptance UNKNOWN); true P280 seed permutation '
             'corrected'],
 'C1-R132': ['round2',
             'round2:364',
             132,
             1,
             'reverify+fix',
             'local',
             'row 132 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-mcp/src/lib.rs',
             'is_expired',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of span-recovered pt source + per-row acceptance suite '
             '+ wired consumer (source present non-git, acceptance UNKNOWN); true P124 seed permutation '
             'corrected'],
 'C1-R133': ['round2',
             'round2:366',
             133,
             1,
             'reverify+fix',
             'local',
             'row 133 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-council/src/lib.rs',
             'approval_threshold_math',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of span-recovered pt source + per-row acceptance suite '
             '+ wired consumer (source present non-git, acceptance UNKNOWN); true P281 seed permutation '
             'corrected'],
 'C1-R134': ['round2',
             'round2:368',
             134,
             1,
             'reverify+fix',
             'local',
             'row 134 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-db/src/lib.rs',
             'atomic_consensus_update',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of span-recovered pt source + per-row acceptance suite '
             '+ wired consumer (source present non-git, acceptance UNKNOWN); true P282 seed permutation '
             'corrected'],
 'C1-R135': ['round2',
             'round2:370',
             135,
             1,
             'reverify+fix',
             'local',
             'row 135 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-reticulum/src/lib.rs',
             'test_announce_invalid_key_length',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of span-recovered pt source + per-row acceptance suite '
             '+ wired consumer (source present non-git, acceptance UNKNOWN); true P125 seed permutation '
             'corrected'],
 'C1-R136': ['round2',
             'round2:372',
             136,
             1,
             'reverify+fix',
             'local',
             'row 136 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-truecrypto/SPEC.md',
             'TrueCrypto — 3×3 Ternary Cryptographic Cube (SPEC)',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of span-recovered pt source + per-row acceptance suite '
             '+ wired consumer (source present non-git, acceptance UNKNOWN); true P283 seed permutation '
             'corrected'],
 'C1-R137': ['round2',
             'round2:374',
             137,
             1,
             'reverify+fix',
             'local',
             'row 137 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'longtail/mine/cl0wnCar69_p1nkSoC/DeCENT_CHAMELEON_PERCYPHON.md',
             'BEAT 3 — THE CHAMELEON NODE: DeCENT × Percyphon × Reticulum',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: recover/hash-pin cl0wnCar69 canonical snapshot + model license/hash (no '
             'local source, bounded); true P284 seed permutation corrected'],
 'C1-R138': ['round2',
             'round2:376',
             138,
             1,
             'reverify+fix',
             'local',
             'row 138 variant A',
             'row-variant-A-reverify-wire',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'palantour-read/pt-oracle-audit/lanes/lane-d/pt-oracle/src/lib.rs',
             'test_byte_span_out_of_bounds',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody + per-crate coverage table vs current graph/memory contracts '
             '(6 scaffolds span-recovered, hypergraph manifest-only UNKNOWN); true P285 seed permutation '
             'corrected'],
 'C1-R139': ['round2',
             'round2:378',
             139,
             1,
             'reverify+fix',
             'nvidia',
             'row 139 variant A',
             'row-variant-A-reverify-wire',
             'exchange/worker.js',
             'exchange/worker.js',
             'pruneHealthObservations',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; true P054 seed '
             'permutation corrected'],
 'C1-R140': ['round2',
             'round2:380',
             140,
             1,
             'reverify+fix',
             'deepseek',
             'row 140 variant A',
             'row-variant-A-reverify-wire',
             'exchange/worker.js',
             'exchange/worker.js',
             'pruneHealthObservations',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; true P055 seed '
             'permutation corrected'],
 'C1-R141': ['round2',
             'round2:382',
             141,
             1,
             'reverify+fix',
             'groq',
             'row 141 variant A',
             'row-variant-A-reverify-wire',
             'exchange/worker.js',
             'exchange/worker.js',
             'pruneHealthObservations',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; true P056 seed '
             'permutation corrected'],
 'C1-R142': ['round2',
             'round2:384',
             142,
             1,
             'reverify+fix',
             'cerebras',
             'row 142 variant A',
             'row-variant-A-reverify-wire',
             'exchange/worker.js',
             'exchange/worker.js',
             'pruneHealthObservations',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; true P057 seed '
             'permutation corrected'],
 'C1-R143': ['round2',
             'round2:386',
             143,
             1,
             'reverify+fix',
             'mistral',
             'row 143 variant A',
             'row-variant-A-reverify-wire',
             'exchange/worker.js',
             'exchange/worker.js',
             'pruneHealthObservations',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; true P058 seed '
             'permutation corrected'],
 'C1-R144': ['round2',
             'round2:388',
             144,
             1,
             'reverify+fix',
             'cohere',
             'row 144 variant A',
             'row-variant-A-reverify-wire',
             'exchange/worker.js',
             'exchange/worker.js',
             'pruneHealthObservations',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; true P059 seed '
             'permutation corrected'],
 'C1-R145': ['round2',
             'round2:390',
             145,
             1,
             'reverify+fix',
             'openrouter',
             'row 145 variant A',
             'row-variant-A-reverify-wire',
             'exchange/worker.js',
             'exchange/worker.js',
             'pruneHealthObservations',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; true P060 seed '
             'permutation corrected'],
 'C1-R146': ['round2',
             'round2:392',
             146,
             1,
             'reverify+fix',
             'ai-router',
             'row 146 variant A',
             'row-variant-A-reverify-wire',
             'exchange/worker.js',
             'exchange/worker.js',
             'pruneHealthObservations',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; true P061 seed '
             'permutation corrected'],
 'C1-R147': ['round2',
             'round2:394',
             147,
             1,
             'reverify+fix',
             'cloudflare',
             'row 147 variant A',
             'row-variant-A-reverify-wire',
             'exchange/worker.js',
             'exchange/worker.js',
             'pruneHealthObservations',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; true P062 seed '
             'permutation corrected'],
 'C1-R148': ['round2',
             'round2:396',
             148,
             1,
             'reverify+fix',
             'friendli',
             'row 148 variant A',
             'row-variant-A-reverify-wire',
             'exchange/worker.js',
             'exchange/worker.js',
             'pruneHealthObservations',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; true P063 seed '
             'permutation corrected'],
 'C1-R149': ['round2',
             'round2:398',
             149,
             1,
             'reverify+fix',
             'zen',
             'row 149 variant A',
             'row-variant-A-reverify-wire',
             'exchange/worker.js',
             'exchange/worker.js',
             'pruneHealthObservations',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; true P064 seed '
             'permutation corrected'],
 'C1-R150': ['round2',
             'round2:400',
             150,
             1,
             'reverify+fix',
             'nvidia',
             'row 150 variant A',
             'row-variant-A-reverify-wire',
             'exchange/worker.js',
             'exchange/worker.js',
             'pruneHealthObservations',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'RETIRE tombstone gpt-oss-20b EOL in worker.js; exact prerequisite to reopen: newer verified '
             'evidence + Zack-approved lifecycle transition; true P208 seed permutation corrected'],
 'C1-R151': ['round2',
             'round2:402',
             151,
             1,
             'reverify+fix',
             'nvidia',
             'row 151 variant A',
             'row-variant-A-reverify-wire',
             'exchange/worker.js',
             'exchange/worker.js',
             'pruneHealthObservations',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized serving probe + served-model attestation (firing lane owns, '
             'this lane no firing); exact model in matrix+register verified; true P209 seed permutation '
             'corrected'],
 'C1-R152': ['round2',
             'round2:404',
             152,
             1,
             'reverify+fix',
             'groq',
             'row 152 variant A',
             'row-variant-A-reverify-wire',
             'exchange/worker.js',
             'exchange/worker.js',
             'pruneHealthObservations',
             'keep:integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized serving probe + served-model attestation (firing lane owns, '
             'this lane no firing); exact model in matrix+register verified; true P210 seed permutation '
             'corrected'],
 'C2-R021': ['refire',
             'round2:209',
             21,
             2,
             'adversarial/break',
             'organelles/ref-credential-broker',
             'row 21 variant B',
             'row-variant-B-adversarial',
             'organelles/crates/ref-credential-broker/src/lib.rs',
             'organelles/crates/ref-credential-broker/src/lib.rs',
             'unprovisioned_organelle_fails_closed',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'operator gate: Zack key-custody decision for production credentials behind broker; '
             'synthetic-secret tests integrated, no real credential touched; adversarial/break UNKNOWN: '
             'executed negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite proving '
             'fail-closed behaviour, or exact blocker above clears first'],
 'C2-R098': ['refire',
             'round2:309',
             98,
             2,
             'adversarial/break',
             'UNKNOWN (not recorded in prior registry)',
             'row 98 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'organelles/crates/organelle-host/src/lib.rs',
             'transport_restriction_native_denied_when_not_declared',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'custody: owner UNKNOWN in registry; no 2026-10-27 live-run receipt in litebox receipts ledger; '
             'prerequisite identify owner + recover/hash-pin receipt; adversarial/break UNKNOWN: executed '
             'negative/malformed/denial + crash-replay controls against owner mechanism not established in '
             'bound source (no firing); prerequisite land/run adversarial suite proving fail-closed '
             'behaviour, or exact blocker above clears first'],
 'C2-R117': ['round2',
             'round2:335',
             117,
             2,
             'adversarial/break',
             'replit',
             'row 117 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R117',
             'integrated',
             'DISPROVEN',
             'residual UNKNOWN: live HERALD deploy not probed (no external calls); source '
             'little-people/v2/herald/app.py compiles in-memory, 401/503 auth patterns present, '
             'EXTERNAL-NO-LOCAL-SOURCE linkage DISPROVEN'],
 'C2-R118': ['round2',
             'round2:337',
             118,
             2,
             'adversarial/break',
             'huggingface',
             'row 118 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'black-box/forge/page-ledger/page_ledger.rs',
             'Deterministic',
             'integrated',
             'DISPROVEN',
             'residual UNKNOWN: live FORGE deploy not probed (no external calls); source '
             'little-people/v2/forge/app.py compiles in-memory, 401/503 auth patterns present, '
             'TOKEN-DIR/external linkage DISPROVEN'],
 'C2-R119': ['round2',
             'round2:339',
             119,
             2,
             'adversarial/break',
             'deno',
             'row 119 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R119',
             'integrated',
             'DISPROVEN',
             'residual UNKNOWN: live TIDE deploy not probed (no external calls); source '
             'little-people/v2/tide/main.ts present, 401/503 auth patterns present, EXTERNAL-NO-LOCAL-SOURCE '
             'linkage DISPROVEN'],
 'C2-R120': ['round2',
             'round2:341',
             120,
             2,
             'adversarial/break',
             'local',
             'row 120 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'palantour-read/pt-oracle-audit/lanes/lane-d/pt-oracle/src/lib.rs',
             'test_byte_span_out_of_bounds',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: recover + hash-pin PALANTOUR repomix pack (only REPOMIX-READ paste in '
             'custody); adversarial/break UNKNOWN: executed negative/malformed/denial + crash-replay '
             'controls against owner mechanism not established in bound source (no firing); prerequisite '
             'land/run adversarial suite proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R121': ['round2',
             'round2:343',
             121,
             2,
             'adversarial/break',
             'local',
             'row 121 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'wreck/wreck-canon/src/lib.rs',
             'policy_derives_from_canon',
             'integrated',
             'DISPROVEN',
             'residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; wreck live '
             'repo + wreck-canon policy_derives_from_canon test anchor present, source-absent/custody claim '
             'DISPROVEN'],
 'C2-R122': ['round2',
             'round2:345',
             122,
             2,
             'adversarial/break',
             'local',
             'row 122 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'palantour-read/pt-oracle-audit/lanes/lane-d/pt-oracle/src/lib.rs',
             'test_byte_span_out_of_bounds',
             'integrated',
             'DISPROVEN',
             'residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; gis/crates '
             'present (>=10 crates) + palantour test anchor present, source-absent/custody claim DISPROVEN'],
 'C2-R123': ['round2',
             'round2:347',
             123,
             2,
             'adversarial/break',
             'local',
             'row 123 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-core/src/lib.rs',
             'hash_bytes',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of span-recovered pt-core source + per-row acceptance '
             'suite + wired consumer (source present non-git, prior repomix-only blocker DISPROVEN); '
             'adversarial/break UNKNOWN: executed negative/malformed/denial + crash-replay controls against '
             'owner mechanism not established in bound source (no firing); prerequisite land/run adversarial '
             'suite proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R124': ['round2',
             'round2:349',
             124,
             2,
             'adversarial/break',
             'local',
             'row 124 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-ledger/src/lib.rs',
             'checkpoint_tamper_detected',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of span-recovered pt-ledger source + per-row '
             'acceptance suite + wired consumer (source present non-git, prior repomix-only blocker '
             'DISPROVEN); adversarial/break UNKNOWN: executed negative/malformed/denial + crash-replay '
             'controls against owner mechanism not established in bound source (no firing); prerequisite '
             'land/run adversarial suite proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R125': ['round2',
             'round2:351',
             125,
             2,
             'adversarial/break',
             'local',
             'row 125 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-absurd/src/lib.rs',
             'test_dedup_key_content_addressed',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of span-recovered pt-absurd source + per-row '
             'acceptance suite + wired consumer (source present non-git, prior repomix-only blocker '
             'DISPROVEN); adversarial/break UNKNOWN: executed negative/malformed/denial + crash-replay '
             'controls against owner mechanism not established in bound source (no firing); prerequisite '
             'land/run adversarial suite proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R126': ['round2',
             'round2:353',
             126,
             2,
             'adversarial/break',
             'local',
             'row 126 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-oracle/src/lib.rs',
             'test_byte_span_out_of_bounds',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of span-recovered pt source + per-row acceptance suite '
             '+ wired consumer (source present non-git, acceptance UNKNOWN); adversarial/break UNKNOWN: '
             'executed negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite proving '
             'fail-closed behaviour, or exact blocker above clears first'],
 'C2-R127': ['round2',
             'round2:355',
             127,
             2,
             'adversarial/break',
             'local',
             'row 127 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-percyphon/src/lib.rs',
             'deterministic',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of span-recovered pt source + per-row acceptance suite '
             '+ wired consumer (source present non-git, acceptance UNKNOWN); adversarial/break UNKNOWN: '
             'executed negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite proving '
             'fail-closed behaviour, or exact blocker above clears first'],
 'C2-R128': ['round2',
             'round2:357',
             128,
             2,
             'adversarial/break',
             'local',
             'row 128 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-decent/src/lib.rs',
             'test_verify_rejects_bad_sig',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of span-recovered pt source + per-row acceptance suite '
             '+ wired consumer (source present non-git, acceptance UNKNOWN); adversarial/break UNKNOWN: '
             'executed negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite proving '
             'fail-closed behaviour, or exact blocker above clears first'],
 'C2-R129': ['round2',
             'round2:359',
             129,
             2,
             'adversarial/break',
             'local',
             'row 129 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-coin/src/lib.rs',
             'aggregated_range_proof_rejects_tampered_commitment',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of span-recovered pt source + per-row acceptance suite '
             '+ wired consumer (source present non-git, acceptance UNKNOWN); adversarial/break UNKNOWN: '
             'executed negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite proving '
             'fail-closed behaviour, or exact blocker above clears first'],
 'C2-R130': ['round2',
             'round2:361',
             130,
             2,
             'adversarial/break',
             'local',
             'row 130 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-semantic/src/lib.rs',
             'COLLECTED_RESEARCH',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of span-recovered pt source + per-row acceptance suite '
             '+ wired consumer (source present non-git, acceptance UNKNOWN); adversarial/break UNKNOWN: '
             'executed negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite proving '
             'fail-closed behaviour, or exact blocker above clears first'],
 'C2-R131': ['round2',
             'round2:363',
             131,
             2,
             'adversarial/break',
             'local',
             'row 131 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-ghost/src/lib.rs',
             'construction',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of span-recovered pt source + per-row acceptance suite '
             '+ wired consumer (source present non-git, acceptance UNKNOWN); adversarial/break UNKNOWN: '
             'executed negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite proving '
             'fail-closed behaviour, or exact blocker above clears first'],
 'C2-R132': ['round2',
             'round2:365',
             132,
             2,
             'adversarial/break',
             'local',
             'row 132 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-mcp/src/lib.rs',
             'is_expired',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of span-recovered pt source + per-row acceptance suite '
             '+ wired consumer (source present non-git, acceptance UNKNOWN); adversarial/break UNKNOWN: '
             'executed negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite proving '
             'fail-closed behaviour, or exact blocker above clears first'],
 'C2-R133': ['round2',
             'round2:367',
             133,
             2,
             'adversarial/break',
             'local',
             'row 133 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-council/src/lib.rs',
             'approval_threshold_math',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of span-recovered pt source + per-row acceptance suite '
             '+ wired consumer (source present non-git, acceptance UNKNOWN); adversarial/break UNKNOWN: '
             'executed negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite proving '
             'fail-closed behaviour, or exact blocker above clears first'],
 'C2-R134': ['round2',
             'round2:369',
             134,
             2,
             'adversarial/break',
             'local',
             'row 134 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-db/src/lib.rs',
             'atomic_consensus_update',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of span-recovered pt source + per-row acceptance suite '
             '+ wired consumer (source present non-git, acceptance UNKNOWN); adversarial/break UNKNOWN: '
             'executed negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite proving '
             'fail-closed behaviour, or exact blocker above clears first'],
 'C2-R135': ['round2',
             'round2:371',
             135,
             2,
             'adversarial/break',
             'local',
             'row 135 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-reticulum/src/lib.rs',
             'test_announce_invalid_key_length',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of span-recovered pt source + per-row acceptance suite '
             '+ wired consumer (source present non-git, acceptance UNKNOWN); adversarial/break UNKNOWN: '
             'executed negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite proving '
             'fail-closed behaviour, or exact blocker above clears first'],
 'C2-R136': ['round2',
             'round2:373',
             136,
             2,
             'adversarial/break',
             'local',
             'row 136 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-truecrypto/SPEC.md',
             'TrueCrypto — 3×3 Ternary Cryptographic Cube (SPEC)',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of span-recovered pt source + per-row acceptance suite '
             '+ wired consumer (source present non-git, acceptance UNKNOWN); adversarial/break UNKNOWN: '
             'executed negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite proving '
             'fail-closed behaviour, or exact blocker above clears first'],
 'C2-R137': ['round2',
             'round2:375',
             137,
             2,
             'adversarial/break',
             'local',
             'row 137 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'longtail/mine/cl0wnCar69_p1nkSoC/DeCENT_CHAMELEON_PERCYPHON.md',
             'BEAT 3 — THE CHAMELEON NODE: DeCENT × Percyphon × Reticulum',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: recover/hash-pin cl0wnCar69 canonical snapshot + model license/hash (no '
             'local source, bounded); adversarial/break UNKNOWN: executed negative/malformed/denial + '
             'crash-replay controls against owner mechanism not established in bound source (no firing); '
             'prerequisite land/run adversarial suite proving fail-closed behaviour, or exact blocker above '
             'clears first'],
 'C2-R138': ['round2',
             'round2:377',
             138,
             2,
             'adversarial/break',
             'local',
             'row 138 variant B',
             'row-variant-B-adversarial',
             '(no local source resolved; custody/context only — do not invent file contents)',
             'palantour-read/pt-oracle-audit/lanes/lane-d/pt-oracle/src/lib.rs',
             'test_byte_span_out_of_bounds',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody + per-crate coverage table vs current graph/memory contracts '
             '(6 scaffolds span-recovered, hypergraph manifest-only UNKNOWN); adversarial/break UNKNOWN: '
             'executed negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite proving '
             'fail-closed behaviour, or exact blocker above clears first'],
 'C2-R139': ['round2',
             'round2:379',
             139,
             2,
             'adversarial/break',
             'nvidia',
             'row 139 variant B',
             'row-variant-B-adversarial',
             'exchange/worker.js',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; '
             'adversarial/break UNKNOWN: executed negative/malformed/denial + crash-replay controls against '
             'owner mechanism not established in bound source (no firing); prerequisite land/run adversarial '
             'suite proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R140': ['round2',
             'round2:381',
             140,
             2,
             'adversarial/break',
             'deepseek',
             'row 140 variant B',
             'row-variant-B-adversarial',
             'exchange/worker.js',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; '
             'adversarial/break UNKNOWN: executed negative/malformed/denial + crash-replay controls against '
             'owner mechanism not established in bound source (no firing); prerequisite land/run adversarial '
             'suite proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R141': ['round2',
             'round2:383',
             141,
             2,
             'adversarial/break',
             'groq',
             'row 141 variant B',
             'row-variant-B-adversarial',
             'exchange/worker.js',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; '
             'adversarial/break UNKNOWN: executed negative/malformed/denial + crash-replay controls against '
             'owner mechanism not established in bound source (no firing); prerequisite land/run adversarial '
             'suite proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R142': ['round2',
             'round2:385',
             142,
             2,
             'adversarial/break',
             'cerebras',
             'row 142 variant B',
             'row-variant-B-adversarial',
             'exchange/worker.js',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; '
             'adversarial/break UNKNOWN: executed negative/malformed/denial + crash-replay controls against '
             'owner mechanism not established in bound source (no firing); prerequisite land/run adversarial '
             'suite proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R143': ['round2',
             'round2:387',
             143,
             2,
             'adversarial/break',
             'mistral',
             'row 143 variant B',
             'row-variant-B-adversarial',
             'exchange/worker.js',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; '
             'adversarial/break UNKNOWN: executed negative/malformed/denial + crash-replay controls against '
             'owner mechanism not established in bound source (no firing); prerequisite land/run adversarial '
             'suite proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R144': ['round2',
             'round2:389',
             144,
             2,
             'adversarial/break',
             'cohere',
             'row 144 variant B',
             'row-variant-B-adversarial',
             'exchange/worker.js',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; '
             'adversarial/break UNKNOWN: executed negative/malformed/denial + crash-replay controls against '
             'owner mechanism not established in bound source (no firing); prerequisite land/run adversarial '
             'suite proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R145': ['round2',
             'round2:391',
             145,
             2,
             'adversarial/break',
             'openrouter',
             'row 145 variant B',
             'row-variant-B-adversarial',
             'exchange/worker.js',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; '
             'adversarial/break UNKNOWN: executed negative/malformed/denial + crash-replay controls against '
             'owner mechanism not established in bound source (no firing); prerequisite land/run adversarial '
             'suite proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R146': ['round2',
             'round2:393',
             146,
             2,
             'adversarial/break',
             'ai-router',
             'row 146 variant B',
             'row-variant-B-adversarial',
             'exchange/worker.js',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; '
             'adversarial/break UNKNOWN: executed negative/malformed/denial + crash-replay controls against '
             'owner mechanism not established in bound source (no firing); prerequisite land/run adversarial '
             'suite proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R147': ['round2',
             'round2:395',
             147,
             2,
             'adversarial/break',
             'cloudflare',
             'row 147 variant B',
             'row-variant-B-adversarial',
             'exchange/worker.js',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; '
             'adversarial/break UNKNOWN: executed negative/malformed/denial + crash-replay controls against '
             'owner mechanism not established in bound source (no firing); prerequisite land/run adversarial '
             'suite proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R148': ['round2',
             'round2:397',
             148,
             2,
             'adversarial/break',
             'friendli',
             'row 148 variant B',
             'row-variant-B-adversarial',
             'exchange/worker.js',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; '
             'adversarial/break UNKNOWN: executed negative/malformed/denial + crash-replay controls against '
             'owner mechanism not established in bound source (no firing); prerequisite land/run adversarial '
             'suite proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R149': ['round2',
             'round2:399',
             149,
             2,
             'adversarial/break',
             'zen',
             'row 149 variant B',
             'row-variant-B-adversarial',
             'exchange/worker.js',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; '
             'adversarial/break UNKNOWN: executed negative/malformed/denial + crash-replay controls against '
             'owner mechanism not established in bound source (no firing); prerequisite land/run adversarial '
             'suite proving fail-closed behaviour, or exact blocker above clears first'],
 'C2-R150': ['round2',
             'round2:401',
             150,
             2,
             'adversarial/break',
             'nvidia',
             'row 150 variant B',
             'row-variant-B-adversarial',
             'exchange/worker.js',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'RETIRE tombstone gpt-oss-20b EOL in worker.js; exact prerequisite to reopen: newer verified '
             'evidence + Zack-approved lifecycle transition; adversarial/break UNKNOWN: executed '
             'negative/malformed/denial + crash-replay controls against owner mechanism not established in '
             'bound source (no firing); prerequisite land/run adversarial suite proving fail-closed '
             'behaviour, or exact blocker above clears first'],
 'C2-R151': ['round2',
             'round2:403',
             151,
             2,
             'adversarial/break',
             'nvidia',
             'row 151 variant B',
             'row-variant-B-adversarial',
             'exchange/worker.js',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized serving probe + served-model attestation (firing lane owns, '
             'this lane no firing); exact model in matrix+register verified; adversarial/break UNKNOWN: '
             'executed negative/malformed/denial + crash-replay controls against owner mechanism not '
             'established in bound source (no firing); prerequisite land/run adversarial suite proving '
             'fail-closed behaviour, or exact blocker above clears first'],
 'C7-R116': ['generated',
             'GEN-C7-R116',
             116,
             7,
             'production-E2E',
             'github-actions',
             '116/296. Name: SCOUT recon agent v2',
             'EXTERNAL-NO-LOCAL-SOURCE',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R116',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'live SCOUT deploy UNKNOWN not probed (no external calls); source little-people/v2/scout '
             'present (EXTERNAL-NO-LOCAL-SOURCE linkage DISPROVEN); production-E2E UNKNOWN: production '
             'entrypoint end-to-end run + receipt incl denials not established in bound source (no firing); '
             'prerequisite land/run production E2E harness proving entrypoint-to-receipt path, or exact '
             'blocker above clears first'],
 'C7-R118': ['generated',
             'GEN-C7-R118',
             118,
             7,
             'production-E2E',
             'huggingface',
             '118/296. Name: FORGE builder agent v2',
             'TOKEN-DIR',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'black-box/forge/page-ledger/page_ledger.rs',
             'Deterministic',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'live FORGE deploy UNKNOWN not probed (no external calls); source little-people/v2/forge/app.py '
             'present (TOKEN-DIR/external linkage DISPROVEN); production-E2E UNKNOWN: production entrypoint '
             'end-to-end run + receipt incl denials not established in bound source (no firing); '
             'prerequisite land/run production E2E harness proving entrypoint-to-receipt path, or exact '
             'blocker above clears first'],
 'C7-R119': ['generated',
             'GEN-C7-R119',
             119,
             7,
             'production-E2E',
             'deno',
             '119/296. Name: TIDE watcher agent v2',
             'EXTERNAL-NO-LOCAL-SOURCE',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R119',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'live TIDE deploy UNKNOWN not probed (no external calls); source little-people/v2/tide/main.ts '
             'present (EXTERNAL-NO-LOCAL-SOURCE linkage DISPROVEN); production-E2E UNKNOWN: production '
             'entrypoint end-to-end run + receipt incl denials not established in bound source (no firing); '
             'prerequisite land/run production E2E harness proving entrypoint-to-receipt path, or exact '
             'blocker above clears first'],
 'C7-R120': ['generated',
             'GEN-C7-R120',
             120,
             7,
             'production-E2E',
             'local',
             '120/296. Name: PALANTOUR repomix pack (Oct 6 recovery)',
             'TOKEN-DIR',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'palantour-read/pt-oracle-audit/lanes/lane-d/pt-oracle/src/lib.rs',
             'test_byte_span_out_of_bounds',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: recover + hash-pin PALANTOUR repomix pack (only REPOMIX-READ paste in '
             'custody); production-E2E UNKNOWN: production entrypoint end-to-end run + receipt incl denials '
             'not established in bound source (no firing); prerequisite land/run production E2E harness '
             'proving entrypoint-to-receipt path, or exact blocker above clears first'],
 'C7-R121': ['generated',
             'GEN-C7-R121',
             121,
             7,
             'production-E2E',
             'local',
             '121/296. Name: Wreck deterministic change governor (live repo)',
             'OWNER-ROOT',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'wreck/wreck-canon/src/lib.rs',
             'policy_derives_from_canon',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first'],
 'C7-R122': ['generated',
             'GEN-C7-R122',
             122,
             7,
             'production-E2E',
             'local',
             '122/296. Name: PALANTOUR crates restored live (gis)',
             'TOKEN-DIR',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'palantour-read/pt-oracle-audit/lanes/lane-d/pt-oracle/src/lib.rs',
             'test_byte_span_out_of_bounds',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; gis/crates present '
             '(source-absent/custody claim DISPROVEN); production-E2E UNKNOWN: production entrypoint '
             'end-to-end run + receipt incl denials not established in bound source (no firing); '
             'prerequisite land/run production E2E harness proving entrypoint-to-receipt path, or exact '
             'blocker above clears first'],
 'C7-R126': ['generated',
             'GEN-C7-R126',
             126,
             7,
             'production-E2E',
             'local',
             '126/296. Name: pt-oracle evidence gating (candidate to proven)',
             'TOKEN-DIR',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-oracle/src/lib.rs',
             'test_byte_span_out_of_bounds',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of span-recovered pt source + per-row acceptance suite '
             '+ wired consumer (source present non-git, acceptance UNKNOWN); production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first'],
 'C7-R137': ['generated',
             'GEN-C7-R137',
             137,
             7,
             'production-E2E',
             'local',
             '137/296. Name: cl0wnCar69_p1nkSoC Android on-device LLM app',
             'CUSTODY-UNKNOWN',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'longtail/mine/cl0wnCar69_p1nkSoC/DeCENT_CHAMELEON_PERCYPHON.md',
             'BEAT 3 — THE CHAMELEON NODE: DeCENT × Percyphon × Reticulum',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: recover/hash-pin cl0wnCar69 canonical snapshot + model license/hash (no '
             'local source, bounded); production-E2E UNKNOWN: production entrypoint end-to-end run + receipt '
             'incl denials not established in bound source (no firing); prerequisite land/run production E2E '
             'harness proving entrypoint-to-receipt path, or exact blocker above clears first'],
 'C7-R138': ['generated',
             'GEN-C7-R138',
             138,
             7,
             'production-E2E',
             'local',
             '138/296. Name: PALANTOUR scaffold crates (named as if built)',
             'TOKEN-DIR',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'palantour-read/pt-oracle-audit/lanes/lane-d/pt-oracle/src/lib.rs',
             'test_byte_span_out_of_bounds',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody + per-crate coverage table vs current graph/memory contracts '
             '(6 scaffolds span-recovered, hypergraph manifest-only UNKNOWN); production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first'],
 'C7-R139': ['generated',
             'GEN-C7-R139',
             139,
             7,
             'production-E2E',
             'nvidia',
             '139/296. Name: Exchange key: NVIDIA NIM',
             'EXCHANGE-ROUTE',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; production-E2E '
             'UNKNOWN: production entrypoint end-to-end run + receipt incl denials not established in bound '
             'source (no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt '
             'path, or exact blocker above clears first'],
 'C7-R140': ['generated',
             'GEN-C7-R140',
             140,
             7,
             'production-E2E',
             'deepseek',
             '140/296. Name: Exchange key: DeepSeek',
             'EXCHANGE-ROUTE',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; production-E2E '
             'UNKNOWN: production entrypoint end-to-end run + receipt incl denials not established in bound '
             'source (no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt '
             'path, or exact blocker above clears first'],
 'C7-R141': ['generated',
             'GEN-C7-R141',
             141,
             7,
             'production-E2E',
             'groq',
             '141/296. Name: Exchange key: Groq',
             'EXCHANGE-ROUTE',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; production-E2E '
             'UNKNOWN: production entrypoint end-to-end run + receipt incl denials not established in bound '
             'source (no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt '
             'path, or exact blocker above clears first'],
 'C7-R142': ['generated',
             'GEN-C7-R142',
             142,
             7,
             'production-E2E',
             'cerebras',
             '142/296. Name: Exchange key: Cerebras',
             'EXCHANGE-ROUTE',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; production-E2E '
             'UNKNOWN: production entrypoint end-to-end run + receipt incl denials not established in bound '
             'source (no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt '
             'path, or exact blocker above clears first'],
 'C7-R143': ['generated',
             'GEN-C7-R143',
             143,
             7,
             'production-E2E',
             'mistral',
             '143/296. Name: Exchange key: Mistral',
             'EXCHANGE-ROUTE',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; production-E2E '
             'UNKNOWN: production entrypoint end-to-end run + receipt incl denials not established in bound '
             'source (no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt '
             'path, or exact blocker above clears first'],
 'C7-R144': ['generated',
             'GEN-C7-R144',
             144,
             7,
             'production-E2E',
             'cohere',
             '144/296. Name: Exchange key: Cohere',
             'EXCHANGE-ROUTE',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; production-E2E '
             'UNKNOWN: production entrypoint end-to-end run + receipt incl denials not established in bound '
             'source (no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt '
             'path, or exact blocker above clears first'],
 'C7-R145': ['generated',
             'GEN-C7-R145',
             145,
             7,
             'production-E2E',
             'openrouter',
             '145/296. Name: Exchange key: OpenRouter',
             'EXCHANGE-ROUTE',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; production-E2E '
             'UNKNOWN: production entrypoint end-to-end run + receipt incl denials not established in bound '
             'source (no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt '
             'path, or exact blocker above clears first'],
 'C7-R146': ['generated',
             'GEN-C7-R146',
             146,
             7,
             'production-E2E',
             'ai-router',
             '146/296. Name: Exchange key: ai-router (failover pool)',
             'EXCHANGE-ROUTE',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; production-E2E '
             'UNKNOWN: production entrypoint end-to-end run + receipt incl denials not established in bound '
             'source (no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt '
             'path, or exact blocker above clears first'],
 'C7-R147': ['generated',
             'GEN-C7-R147',
             147,
             7,
             'production-E2E',
             'cloudflare',
             '147/296. Name: Exchange key: Cloudflare Workers AI (via lucidota-ai proxy)',
             'EXCHANGE-ROUTE',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; production-E2E '
             'UNKNOWN: production entrypoint end-to-end run + receipt incl denials not established in bound '
             'source (no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt '
             'path, or exact blocker above clears first'],
 'C7-R148': ['generated',
             'GEN-C7-R148',
             148,
             7,
             'production-E2E',
             'friendli',
             '148/296. Name: Exchange key: Friendli',
             'EXCHANGE-ROUTE',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; production-E2E '
             'UNKNOWN: production entrypoint end-to-end run + receipt incl denials not established in bound '
             'source (no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt '
             'path, or exact blocker above clears first'],
 'C7-R149': ['generated',
             'GEN-C7-R149',
             149,
             7,
             'production-E2E',
             'zen',
             '149/296. Name: Exchange key: Zen / OpenCode',
             'EXCHANGE-ROUTE',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized live serving/credential probe (firing lane/Zack spend grant if '
             'paid) + broker/quota binding; matrix+register refs verified, listing!=serving; production-E2E '
             'UNKNOWN: production entrypoint end-to-end run + receipt incl denials not established in bound '
             'source (no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt '
             'path, or exact blocker above clears first'],
 'C7-R150': ['generated',
             'GEN-C7-R150',
             150,
             7,
             'production-E2E',
             'nvidia',
             '150/296. Name: Nvidia NIM chat openai/gpt-oss-20b (DEAD 2026-11-21)',
             'PROVIDER-MODEL',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'RETIRE tombstone gpt-oss-20b EOL in worker.js; exact prerequisite to reopen: newer verified '
             'evidence + Zack-approved lifecycle transition; production-E2E UNKNOWN: production entrypoint '
             'end-to-end run + receipt incl denials not established in bound source (no firing); '
             'prerequisite land/run production E2E harness proving entrypoint-to-receipt path, or exact '
             'blocker above clears first'],
 'C7-R151': ['generated',
             'GEN-C7-R151',
             151,
             7,
             'production-E2E',
             'nvidia',
             '151/296. Name: Exchange proven: NIM google/gemma-4-31b-it (inference)',
             'EXCHANGE-ROUTE',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized serving probe + served-model attestation (firing lane owns, '
             'this lane no firing); exact model in matrix+register verified; production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first'],
 'C7-R152': ['generated',
             'GEN-C7-R152',
             152,
             7,
             'production-E2E',
             'groq',
             '152/296. Name: Exchange proven: Groq qwen/qwen3.8-27b (inference)',
             'EXCHANGE-ROUTE',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized serving probe + served-model attestation (firing lane owns, '
             'this lane no firing); exact model in matrix+register verified; production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first'],
 'C7-R153': ['generated',
             'GEN-C7-R153',
             153,
             7,
             'production-E2E',
             'cerebras',
             '153/296. Name: Exchange proven: Cerebras qwen-3.8-27b (inference)',
             'EXCHANGE-ROUTE',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized serving probe + served-model attestation (firing lane owns, '
             'this lane no firing); exact model in matrix+register verified; production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first'],
 'C7-R154': ['generated',
             'GEN-C7-R154',
             154,
             7,
             'production-E2E',
             'mistral',
             '154/296. Name: Exchange proven: Mistral ministral-14b-latest (inference)',
             'EXCHANGE-ROUTE',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized serving probe + served-model attestation (firing lane owns, '
             'this lane no firing); exact model in matrix+register verified; production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first'],
 'C7-R155': ['generated',
             'GEN-C7-R155',
             155,
             7,
             'production-E2E',
             'cohere',
             '155/296. Name: Exchange proven: Cohere command-r7b-12-2024 (inference)',
             'EXCHANGE-ROUTE',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'exchange/docs/provider-matrix-w5.csv',
             'command-r7b-12-2024',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized serving probe + served-model attestation (firing lane owns, '
             'this lane no firing); exact model in matrix+register verified; production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first'],
 'C7-R156': ['generated',
             'GEN-C7-R156',
             156,
             7,
             'production-E2E',
             'cloudflare',
             '156/296. Name: Exchange proven: Cloudflare @cf/google/gemma-4-26b-a4b-it (inference)',
             'EXCHANGE-ROUTE',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'exchange/docs/provider-matrix-w5.csv',
             '@cf/google/gemma-4-26b-a4b-it',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized serving probe + served-model attestation (firing lane owns, '
             'this lane no firing); exact model in matrix+register verified; production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first'],
 'C7-R157': ['generated',
             'GEN-C7-R157',
             157,
             7,
             'production-E2E',
             'nvidia',
             '157/296. Name: Exchange proven: NIM nvidia/nemotron-3-embed-1b (embedding, 2048 dims)',
             'EXCHANGE-ROUTE',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'exchange/docs/provider-matrix-w5.csv',
             'nvidia/nemotron-3-embed-1b',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized serving probe + served-model attestation (firing lane owns, '
             'this lane no firing); exact model in matrix+register verified; production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first'],
 'C7-R158': ['generated',
             'GEN-C7-R158',
             158,
             7,
             'production-E2E',
             'cloudflare',
             '158/296. Name: Exchange proven: Cloudflare @cf/baai/bge-base-en-v1.5 (embedding, 768 dims)',
             'EXCHANGE-ROUTE',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'exchange/docs/provider-matrix-w5.csv',
             '@cf/baai/bge-base-en-v1.5',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized serving probe + served-model attestation (firing lane owns, '
             'this lane no firing); exact model in matrix+register verified; production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first'],
 'C7-R159': ['generated',
             'GEN-C7-R159',
             159,
             7,
             'production-E2E',
             'ai-router',
             '159/296. Name: Exchange proven: ai-router failover pool (unpinned inference only)',
             'EXCHANGE-ROUTE',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'exchange/docs/provider-matrix-w5.csv',
             'ai-router',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized serving probe + served-model attestation (firing lane owns, '
             'this lane no firing); exact model in matrix+register verified; production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first'],
 'C7-R160': ['generated',
             'GEN-C7-R160',
             160,
             7,
             'production-E2E',
             'openrouter',
             '160/296. Name: Exchange proven: OpenRouter baidu/ernie-5.5-flash-preview:free (inference)',
             'EXCHANGE-ROUTE',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'exchange/worker.js',
             'pruneHealthObservations',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: authorized serving probe + served-model attestation (firing lane owns, '
             'this lane no firing); exact model in matrix+register verified; production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first'],
 'C7-R161': ['generated',
             'GEN-C7-R161',
             161,
             7,
             'production-E2E',
             'local',
             '161/296. Name: Indy polycareer treelite routing gate (candidate organelle)',
             'TOKEN-DIR',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'indy-reads/src/lib.rs',
             'vcs_clean',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: recover donor model/schema/manifest + provenance then bind existing '
             'policy/selection contracts (no bound local source, bounded); production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first'],
 'C7-R162': ['generated',
             'GEN-C7-R162',
             162,
             7,
             'production-E2E',
             'local',
             '162/296. Name: Indy polycareer role-router (candidate organelle)',
             'TOKEN-DIR',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'indy-reads/src/lib.rs',
             'vcs_clean',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: recover donor model/schema/manifest + provenance then bind existing '
             'policy/selection contracts (no bound local source, bounded); production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first'],
 'C7-R163': ['generated',
             'GEN-C7-R163',
             163,
             7,
             'production-E2E',
             'local',
             '163/296. Name: soleita organelle (codon so)',
             'TOKEN-DIR',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R163',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: recover donor model/schema/manifest + provenance then bind existing '
             'policy/selection contracts (no bound local source, bounded); production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first'],
 'C7-R181': ['generated',
             'GEN-C7-R181',
             181,
             7,
             'production-E2E',
             'router-core',
             '181/296. Name: router_core_decision_engine',
             'PATH-RESOLVED',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'aggravated-98-wave2/louisiana-recovered/src/crates/router-core/src/bandit.rs',
             'cooling_arm_loses_to_eligible_but_is_never_excluded',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: recover + hash-pin canonical owner source tree (top-level absent bounded; '
             'copies elsewhere identity unadjudicated); production-E2E UNKNOWN: production entrypoint '
             'end-to-end run + receipt incl denials not established in bound source (no firing); '
             'prerequisite land/run production E2E harness proving entrypoint-to-receipt path, or exact '
             'blocker above clears first'],
 'C7-R182': ['generated',
             'GEN-C7-R182',
             182,
             7,
             'production-E2E',
             'router-capindex',
             '182/296. Name: capability_index_retrieval',
             'PATH-RESOLVED',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'aggravated-98-wave2/louisiana-recovered/src/crates/router-capindex/src/lib.rs',
             'sql_candidates_by_tag',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: recover + hash-pin canonical owner source tree (top-level absent bounded; '
             'copies elsewhere identity unadjudicated); production-E2E UNKNOWN: production entrypoint '
             'end-to-end run + receipt incl denials not established in bound source (no firing); '
             'prerequisite land/run production E2E harness proving entrypoint-to-receipt path, or exact '
             'blocker above clears first'],
 'C7-R183': ['generated',
             'GEN-C7-R183',
             183,
             7,
             'production-E2E',
             'router-compose',
             '183/296. Name: composition_and_strategy_selection',
             'PATH-UNRESOLVED',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'nim-2000-2026-12-24/generated-index.csv',
             'GEN-C3-R183',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'true P183=Row169 panopticon; production-E2E UNKNOWN: production entrypoint end-to-end run + '
             'receipt incl denials not established in bound source (no firing); prerequisite land/run '
             'production E2E harness proving entrypoint-to-receipt path, or exact blocker above clears '
             'first'],
 'C7-R184': ['generated',
             'GEN-C7-R184',
             184,
             7,
             'production-E2E',
             'babel',
             '184/296. Name: babel_metamorphic_verification_gate',
             'PATH-RESOLVED',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'babel/src/checker.rs',
             'block_ids',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first'],
 'C7-R186': ['generated',
             'GEN-C7-R186',
             186,
             7,
             'production-E2E',
             'graphapp',
             '186/296. Name: graphapp_graph_kernels_focal_anytime_dzig',
             'PATH-RESOLVED',
             'organelles/crates/graphapp/src/selfcorrect.rs',
             'aggravated-98-wave2/louisiana-recovered/src/crates/graphapp/src/anytime.rs',
             'anytime_landmark_astar_with_scratch',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first'],
 'C7-R187': ['generated',
             'GEN-C7-R187',
             187,
             7,
             'production-E2E',
             'graphapp',
             '187/296. Name: graphapp_merge_and_permission_grants',
             'PATH-RESOLVED',
             'organelles/crates/graphapp/src/merge.rs',
             'aggravated-98-wave2/louisiana-recovered/src/crates/graphapp/src/merge.rs',
             'mark_failed',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first'],
 'C7-R188': ['generated',
             'GEN-C7-R188',
             188,
             7,
             'production-E2E',
             'lowland',
             '188/296. Name: lowland_boundary_enforcement',
             'PATH-RESOLVED',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'aggravated-98-wave2/louisiana-recovered/src/crates/lowland/src/claim.rs',
             'regression_adv_lowland_01_rejects_whitespace_claim_and_empty_pin',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first'],
 'C7-R189': ['generated',
             'GEN-C7-R189',
             189,
             7,
             'production-E2E',
             'luci2ota-bin',
             '189/296. Name: luci2ota_bin_encrypted_sqlite_store',
             'PATH-RESOLVED',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-bin/src/store.rs',
             'ds09_utf8_casefold_snippet_limit_zero_and_token_index_tamper_defense',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs '
             'OPERATION-LOUISIANA) + git custody landing; candidate_patch corrupt/fragment as supplied (git '
             'apply --check fails), pinned unapplied; production-E2E UNKNOWN: production entrypoint '
             'end-to-end run + receipt incl denials not established in bound source (no firing); '
             'prerequisite land/run production E2E harness proving entrypoint-to-receipt path, or exact '
             'blocker above clears first'],
 'C7-R191': ['generated',
             'GEN-C7-R191',
             191,
             7,
             'production-E2E',
             'luci2ota-core',
             '191/296. Name: core_primitives_evidence_hlc_lifecycle_working_set',
             'PATH-RESOLVED',
             'louisiana-staging-merge/crates/luci2ota-core/src/evidence.rs',
             'aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-core/src/canon.rs',
             'write_canonical_value',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs '
             'OPERATION-LOUISIANA) + git custody landing; production-E2E UNKNOWN: production entrypoint '
             'end-to-end run + receipt incl denials not established in bound source (no firing); '
             'prerequisite land/run production E2E harness proving entrypoint-to-receipt path, or exact '
             'blocker above clears first'],
 'C7-R195': ['generated',
             'GEN-C7-R195',
             195,
             7,
             'production-E2E',
             'full-send/projects/krampus-chimney/chimney-etl',
             '195/296. Name: chimney-etl staged ETL pipeline (extract→parse→stage→embed→graph→retrieve over '
             'corpus inputs, 15 etl-wire assembly phases)',
             'PATH-RESOLVED',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'full-send/wo-screenshot/README.md',
             'WO-SCREENSHOT — Perception-verification two-step for screenshot lanes',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first'],
 'C7-R196': ['generated',
             'GEN-C7-R196',
             196,
             7,
             'production-E2E',
             'chimney-etl/etl-exchange + organelle-core-adapter',
             '196/296. Name: etl-exchange: source-event identity / exchange format for ETL records',
             'PATH-RESOLVED',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'full-send/projects/krampus-chimney/chimney-etl/organelle-core-adapter/src/lib.rs',
             'adapter_rejects_wrong_typed_fanout_output',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first'],
 'C7-R197': ['generated',
             'GEN-C7-R197',
             197,
             7,
             'production-E2E',
             'chimney-etl/etl-retrieve',
             '197/296. Name: etl-retrieve: retrieval over the ETL graph/FTS store',
             'PATH-RESOLVED',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'full-send/projects/krampus-chimney/chimney-etl/etl-retrieve/src/cli.rs',
             'usage_error',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first'],
 'C7-R198': ['generated',
             'GEN-C7-R198',
             198,
             7,
             'production-E2E',
             'chimney-etl',
             '198/296. Name: etl-guard / etl-lint / etl-scrub / etl-custody / etl-lineage / etl-monitor / '
             'etl-digest / etl-schema: pipeline governance stages (validation, linting, scrubbing, custody '
             'chain, lineage, monitoring, digest, schema)',
             'PATH-RESOLVED',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'full-send/projects/krampus-chimney/chimney-etl/etl-lint/src/lib.rs',
             'unknown_key_rejected_in_each_section_and_top_level',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence (chimney-etl source present; '
             'sibling seed-permutation NIM-model blocker is another row, not inherited); production-E2E '
             'UNKNOWN: production entrypoint end-to-end run + receipt incl denials not established in bound '
             'source (no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt '
             'path, or exact blocker above clears first'],
 'C7-R199': ['generated',
             'GEN-C7-R199',
             199,
             7,
             'production-E2E',
             'chimney-etl',
             '199/296. Name: etl-embed family: three interchangeable embedding lanes (cf-embed Cloudflare, '
             'nv-embed NVIDIA, fb-embed fallback) + merge-embeddings + etl-load-embeddings (arrow rows)',
             'PATH-RESOLVED',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'full-send/projects/krampus-chimney/chimney-etl/cf-embed/src/main.rs',
             'implementation',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'true P199=Row99 NIM nemotron-3-ultra-550b-a55b in registry, serving UNKNOWN; production-E2E '
             'UNKNOWN: production entrypoint end-to-end run + receipt incl denials not established in bound '
             'source (no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt '
             'path, or exact blocker above clears first'],
 'C7-R200': ['generated',
             'GEN-C7-R200',
             200,
             7,
             'production-E2E',
             'chimney-etl',
             '200/296. Name: etl-duck / etl-arrow / etl-graph / etl-er / etl-epic / etl-native / '
             'etl-bounded-io / etl-harness / etl-sources: DuckDB export, Arrow conversion, graph build, '
             'entity resolution, epic grouping, native store, bounded IO, test harness, source registry',
             'PATH-RESOLVED',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'full-send/projects/krampus-chimney/chimney-etl/etl-arrow/src/lib.rs',
             'etl_arrow_error_suggestion_present',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence (chimney-etl source present; '
             'sibling seed-permutation NIM-model blocker is another row, not inherited); production-E2E '
             'UNKNOWN: production entrypoint end-to-end run + receipt incl denials not established in bound '
             'source (no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt '
             'path, or exact blocker above clears first'],
 'C7-R202': ['generated',
             'GEN-C7-R202',
             202,
             7,
             'production-E2E',
             'polymath-factory/work-r1/exchange-rs-probe',
             '202/296. Name: exchange-rs-probe: AI-provider adapter probing with claim semantics (which lane '
             'claims which provider), HTTP timeout/status classification, ballot over probe results',
             'PATH-RESOLVED',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'polymath-factory/work-r1/exchange-rs-probe/exchange-core/tests/envelope_wire_repro.rs',
             'wire_ordered_envelope_verifies',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first'],
 'C7-R203': ['generated',
             'GEN-C7-R203',
             203,
             7,
             'production-E2E',
             'polymath-factory/work-r1/organeyes',
             '203/296. Name: organeyes: work-order wave dispatcher gated on verified receipts + '
             'prerequisites (file/state based, no lease)',
             'PATH-RESOLVED',
             'polymath-factory/work-r1/organeyes/dispatch.py',
             'polymath-factory/work-r1/organeyes/src/ingest.rs',
             'missing_file_is_e_io',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first'],
 'C7-R204': ['generated',
             'GEN-C7-R204',
             204,
             7,
             'production-E2E',
             'polymath-factory/work-r1/organeyes-oneshot (+ organeyes/src)',
             '204/296. Name: organeyes analytics (oneshot): graph leverage analysis - betweenness, '
             'articulation points, layer SPOF, blast radius, leverage chains, with ternary verdict '
             'discipline (unverified edge => leverage UNKNOWN, not sourced)',
             'PATH-RESOLVED',
             '(no resolved local source; custody/context only — do not invent file contents)',
             'polymath-factory/work-r1/organeyes-oneshot/src/main.rs',
             'exit_code_contract_documented',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'per-row acceptance suite + wired consumer beyond source presence; production-E2E UNKNOWN: '
             'production entrypoint end-to-end run + receipt incl denials not established in bound source '
             '(no firing); prerequisite land/run production E2E harness proving entrypoint-to-receipt path, '
             'or exact blocker above clears first'],
 'C7-R205': ['generated',
             'GEN-C7-R205',
             205,
             7,
             'production-E2E',
             'full-throttle/ontology',
             '205/296. Name: GO ontology contract validator, dual implementation: Python oracle '
             '(slot4-contracts/validate.py) and Rust port (validator-rs) with JCS canonical JSON + sha256',
             'PATH-PARTIAL',
             'full-throttle/ontology/slot4-contracts/validate.py',
             'full-throttle/ontology/slot4-contracts/validate.py',
             'check_reservation_exactly_one_target_and_holder',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'operator gate: Zack: key/ontology/personal-data decision — integration = decision packet + '
             'independent work around gate; production-E2E UNKNOWN: production entrypoint end-to-end run + '
             'receipt incl denials not established in bound source (no firing); prerequisite land/run '
             'production E2E harness proving entrypoint-to-receipt path, or exact blocker above clears '
             'first'],
 'C7-R206': ['generated',
             'GEN-C7-R206',
             206,
             7,
             'production-E2E',
             'full-throttle/recursive-repr',
             '206/296. Name: recursive-repr: canonical recursive graph representation - MicroGraph with '
             'deterministic content id over atoms/patterns/opaque nodes',
             'PATH-RESOLVED',
             'full-throttle/recursive-repr/src/lib.rs',
             'full-throttle/recursive-repr/src/store.rs',
             'unknown_graph_rejected',
             'integrated-blocker-receipt',
             'UNKNOWN',
             'exact prerequisite: git custody landing of non-git owner source + per-row acceptance suite + '
             'wired consumer (source present, acceptance UNKNOWN); production-E2E UNKNOWN: production '
             'entrypoint end-to-end run + receipt incl denials not established in bound source (no firing); '
             'prerequisite land/run production E2E harness proving entrypoint-to-receipt path, or exact '
             'blocker above clears first']}

def field(prompt,name):
    m=re.search(rf"^- {re.escape(name)}: (.*)$",prompt,re.M)
    return m.group(1) if m else ""
def check(row_override=None,anchor_override=None):
    errs=[];checks=0
    led=list(csv.DictReader(open(BASE/"integration-ledger.csv")))
    by={r["call_id"]:r for r in led}
    gen_q={q["id"]:q for q in map(json.loads,open(BASE/"generated-quarantine/results.jsonl"))}
    gen_p={p["id"]:p for p in map(json.loads,open(BASE/"generated-prompts.jsonl"))}
    gen_i={r["id"]:r for r in csv.DictReader(open(BASE/"generated-index.csv"))}
    r2_p={int(p["id"]):p for p in map(json.loads,open(W/"round2-prompt-pack/prompts.jsonl"))}
    r2_q={int(q["id"]):q for q in map(json.loads,open(W/"round2-prompt-pack/quarantine/results.jsonl"))}
    att=[json.loads(l) for l in open(BASE/"firing-attempts.jsonl")]
    chunk=[a for a in att if float(a["ts"])>=1798202798 and float(a["ts"])<=1798205501]
    usable=[a for a in chunk if str(a["usable"])=="True"]
    checks+=10
    if len(T)!=129: errs.append(f"table={len(T)} != 129")
    if Counter(v[0] for v in T.values())!=Counter({"generated":54,"round2":73,"refire":2}):
        errs.append(f"phase split {Counter(v[0] for v in T.values())}")
    if Counter(v[11] for v in T.values())!=Counter({"integrated-blocker-receipt":86,"keep:integrated-blocker-receipt":32,"keep:integrated":6,"integrated":5}):
        errs.append(f"disposition split {Counter(v[11] for v in T.values())}")
    if {a["call_id"] for a in usable}!={k for k in T}:
        errs.append("chunk usable call_ids != table")
    if Counter(a["phase"] for a in usable)!=Counter({"generated":54,"round2":73,"refire":2}):
        errs.append(f"chunk phase split {Counter(a['phase'] for a in usable)}")
    if [(a["call_id"],a["status"]) for a in chunk if str(a["usable"])!="True"]!=[("C7-R201","error")]:
        errs.append("chunk non-usable != [C7-R201 error]")
    # denominators are a floor, not a freeze: firing lane may append after this batch
    if len(att)<1320 or len(gen_q)<325 or len(r2_q)<404:
        errs.append(f"denominator shrank att={len(att)} gen_q={len(gen_q)} r2_q={len(r2_q)}")
    if len(gen_i)!=325 or len(gen_p)!=325:
        errs.append(f"generated index/prompts {len(gen_i)}/{len(gen_p)} != 325")
    receipts=(W/"compute/lane-c-receipts/RECEIPTS-generated54-refire2-round2-73.md").read_text(errors="ignore")
    for cid,(phase,src,row,cycle,angle,owner,name,linkage,sp,af,anchor,disp,adj,blocker) in sorted(T.items()):
        slot=by.get(cid);checks+=1
        if not slot: errs.append(f"{cid} not in ledger");continue
        erow=row_override if (row_override and cid==sorted(T)[0]) else row
        if phase=="generated":
            p,q,ix=gen_p.get(src),gen_q.get(src),gen_i.get(src)
            if not p or not q or not ix: errs.append(f"{cid} {src} missing prompt/result/index");continue
            binding=[("prompt sha",hashlib.sha256(p["prompt"].encode()).hexdigest()==p["sha256"]==q["prompt_sha256"]==ix["sha256"]),
                     ("prompt row",int(p["row"])==erow and int(q["row"])==row and int(ix["row"])==row),
                     ("cycle/angle",int(p["cycle"])==int(q["cycle"])==cycle and p["angle"]==q["angle"]==angle),
                     ("source_path pin",p["source_path"]==ix["source_path"]==sp),
                     ("prompt name",field(p["prompt"],"Row")==name),
                     ("prompt owner",field(p["prompt"],"Owner").startswith(owner+". Priority:")),
                     ("prompt linkage",field(p["prompt"],"Linkage status").split(" \u2014")[0]==linkage),
                     ("content chars",int(q["content_chars"])==len(q["content"]))]
        else:
            i=int(src.split(":")[1]); p,q=r2_p.get(i),r2_q.get(i)
            if not p or not q: errs.append(f"{cid} {src} missing prompt/result");continue
            binding=[("prompt sha",hashlib.sha256(p["prompt"].encode()).hexdigest()==p["sha256"]==q["prompt_sha256"]),
                     ("prompt row",p["ref"]==name and name.startswith(f"row {erow} variant")),
                     ("cycle/angle",linkage==p["block"] and ((cycle==1 and "variant-A" in linkage) or (cycle==2 and "variant-B" in linkage))),
                     ("source_path pin",p["source_path"]==sp),
                     ("prompt name",f"Reference: {name}" in p["prompt"]),
                     ("prompt owner",True),
                     ("prompt linkage",p["block"]==linkage),
                     ("content chars",len(q["content"])>1000)]
        tail=q["content"][q["content"].rfind("VERDICT"):] if "VERDICT" in q["content"] else ""
        allowed={disp} if not disp.startswith("keep:") else {disp[5:]}
        if not disp.startswith("keep:"): allowed|={"queued-generated","queued-generated-custody","queued-existing","error-refire"}
        checks_list=[("ledger source_job",slot["source_job"]==src),
            ("ledger row/cycle/angle/owner",int(slot["row"])==row and int(slot["cycle"])==cycle and slot["angle"]==angle and slot["owner"]==owner),
            ("usable/ok/stop",q["status"]=="ok" and q["finish_reason"]=="stop" and str(q.get("usable"))=="True"),
            ("model",q["model_requested"]=="nvidia/nemotron-3.5-super-vl-120b-a12b" and q["served_model"]=="private/nvidia/nemotron-3.5-super-120b-a12b"),
            ("ledger model pre/post",slot["model"] in ("qwen/qwen4-35b-a3b","nvidia/nemotron-3.5-super-vl-120b-a12b")),
            ("6 sections",all(re.search(rf"\b{h}\b",q["content"]) for h in ["AUDIT","DESIGN","CODE","TEST","ADVERSARIAL","VERDICT"])),
            ("verdict UNKNOWN tail","UNKNOWN" in tail[:800]),
            ("receipts row",cid in receipts and src in receipts),
            ("ledger status",slot["status"] in allowed),
            ("blocker non-empty",bool(blocker.strip())),
            ]+binding
        if disp.startswith("keep:"):
            art=slot["integration_artifact"].split(" + ")[0].strip()
            checks_list+=[("keep artifact exists",(W/art).exists()),
                          ("keep test_result",bool(slot["test_result"].strip())),
                          ("keep commit exists",subprocess.run(["git","-C",str(W/"compute"),"cat-file","-e",slot["commit"]+"^{commit}"],capture_output=True).returncode==0),
                          ("keep adjudication",slot["adjudication"]==adj)]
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
    # integrated-five source controls (117-122)
    for rel in ["little-people/v2/herald/app.py","little-people/v2/forge/app.py"]:
        t=(W/rel).read_text(errors="ignore"); checks+=2
        try: compile(t,rel,"exec"); ok=True
        except SyntaxError: ok=False
        if not ok: errs.append(f"{rel} in-memory compile failed")
        if t.count("401")<1 or t.count("503")<1: errs.append(f"{rel} 401/503 auth patterns missing")
    tide=(W/"little-people/v2/tide/main.ts").read_text(errors="ignore"); checks+=1
    if tide.count("401")<1 or tide.count("503")<1: errs.append("tide main.ts 401/503 auth patterns missing")
    checks+=2
    if "policy_derives_from_canon" not in (W/"wreck/wreck-canon/src/lib.rs").read_text(errors="ignore"):
        errs.append("wreck policy_derives_from_canon anchor missing")
    if len([d for d in (W/"gis/crates").iterdir() if d.is_dir()])<10:
        errs.append("gis/crates <10 dirs")
    return checks,errs
if __name__=="__main__":
    if "--self-test" in sys.argv:
        _,e1=check(row_override=999)
        _,e2=check(anchor_override="ANCHOR_THAT_DOES_NOT_EXIST_XYZ")
        assert any("prompt row" in e for e in e1),e1
        assert any("anchor missing" in e for e in e2),e2
        print("self-test PASS: permuted row binding and bogus anchor both detected")
    checks,errs=check()
    print(f"slots=129 (generated54+refire2+round2-73) dispositions={dict(Counter(v[11] for v in T.values()))} phases={dict(Counter(v[0] for v in T.values()))}")
    print(f"checks={checks} errors={len(errs)}")
    for e in errs: print("ERR",e)
    sys.exit(1 if errs else 0)
