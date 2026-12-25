#!/usr/bin/env python3
"""C6 BUILD integration probe: 125 usable slots (snapshot rechecked at dispatch).
No NIM fired; reads quarantine + staged prompts + ledger + live source only.
Rechecked: BUILD usable distinct 245 = 120 already integrated (92 integrated
+ 28 blocker-receipt) + 125 new queued-existing; this probe covers the 125.
Binding per slot by job id: ledger source_job/row/owner, calls.csv
registry_row/full_registry_id/kind, binding-manifest registry_row +
bound_request_sha256 (recomputed over staged bytes), staged prompt Job ID +
Registry identity (row/registry_id/owner/canonical_name), content
job_id/registry_id. 124/125 contents parse as JSON (118 CUSTODY_BLOCKED +
6 PROPOSAL); C6-R133 content is malformed JSON, pinned UNKNOWN
blocker-receipt. 4 candidate_patches all corrupt as supplied (git apply
--check fails, pinned, none applied). Claim citations resolve with in-range
spans except 13 pinned metadata citations in 10 slots. Adjudication vs full
local source: negative-control/mechanism anchor present in bound owner
source (presence, not acceptance proof; residual UNKNOWN recorded).
Excerpt-bound CUSTODY_BLOCKED refuted by full source = DISPROVEN; PROPOSAL
with verified anchor = PROVEN; inherited exact blocker from same-row
C5/C1/C2 blocker-receipt (operator/custody/live/non-git prerequisite) =
integrated-blocker-receipt with that exact blocker.
Usage: probe_c6_build_125.py [--self-test]
"""
import csv, hashlib, json, re, subprocess, sys, tempfile, os
from collections import Counter
from pathlib import Path
W = Path.home() / "workspace"
THIRD = W / "nim-third-1000-2026-12-24"
# call_id -> [adjudication, status, anchor_file, anchor, blocker_or_residual, name, job]
T = {
 "C6-R070": [
  "DISPROVEN",
  "integrated",
  "litebox-organelle-host/src/tarball.rs",
  "truncated_elf_fails_closed",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control-test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "guest_tarball_build",
  "LUC-NIM-1000-0422"
 ],
 "C6-R074": [
  "PROVEN",
  "integrated",
  "canon/src/deploy.rs",
  "wrong_embedded_key_is_unknown",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; candidate_patch corrupt as supplied (git apply --check fails), not applied - existing negative-control-test anchor verified instead",
  "signed_deployment_identity_manifest",
  "LUC-NIM-1000-0426"
 ],
 "C6-R091": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "/opt/hatch/connectors/github/CONNECTOR.md",
  "Connect the account",
  "live connector status probe outside lane authorization (no live probe in this lane); connector custody/docs verified offline",
  "GitHub MCP connector",
  "LUC-NIM-1000-0436"
 ],
 "C6-R093": [
  "DISPROVEN",
  "integrated",
  "full-take/build-v4.py",
  "iter_json_stream",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "full-take graph v4",
  "LUC-NIM-1000-0438"
 ],
 "C6-R094": [
  "DISPROVEN",
  "integrated",
  "wave8-custody/cm/lucidota-cm-runtime/README.md",
  "LUCIDOTA Cognitive Multiplex / PROVE \u2014 runnable local reference (2026-10-25)",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing source-anchor anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "LUCIDOTA-CM reference bundle 2026-10-25",
  "LUC-NIM-1000-0439"
 ],
 "C6-R095": [
  "DISPROVEN",
  "integrated",
  "wave8-custody/cm/lucidota-cm-runtime/cm.py",
  "inventory_sources",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "CM-001 Rust implementation (local)",
  "LUC-NIM-1000-0440"
 ],
 "C6-R096": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "wave8-custody/cm/lucidota-cm-runtime/organelles/cognitive-multiplex.manifest.json",
  "schema_version",
  "inventory has 32 entries not claimed 38; completeness of 38-organelle manifest unproven",
  "CM 38 organelles: manifest inventory",
  "LUC-NIM-1000-0441"
 ],
 "C6-R097": [
  "PROVEN",
  "integrated",
  "capability-registry/src/bin/serve.rs",
  "read_records",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; candidate_patch corrupt as supplied (git apply --check fails), not applied - existing test/function anchor verified instead",
  "capreg-serve (Unix socket query surface)",
  "LUC-NIM-1000-0442"
 ],
 "C6-R098": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "organelles/crates/organelle-host/src/lib.rs",
  "transport_restriction_native_denied_when_not_declared",
  "custody: owner UNKNOWN in registry; no 2026-10-27 live-run receipt in litebox receipts ledger; prerequisite identify owner + recover/hash-pin receipt",
  "organelle-host live run 2026-10-27",
  "LUC-NIM-1000-0443"
 ],
 "C6-R099": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "pruneHealthObservations",
  "serving probe requires authorized NIM call (lane forbidden to fire); consumer refs verified offline",
  "Nvidia NIM chat nvidia/nemotron-3.5-super-vl-120b-a12b",
  "LUC-NIM-1000-0444"
 ],
 "C6-R100": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "pruneHealthObservations",
  "serving probe requires authorized NIM call (lane forbidden to fire); consumer refs verified offline",
  "Nvidia NIM chat nvidia/nemotron-3.5-lightning-30b-a3b",
  "LUC-NIM-1000-0445"
 ],
 "C6-R101": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "pruneHealthObservations",
  "authorized NIM serving probe + served-model attestation for this model (no firing in this lane); listing/consumer refs verified offline, listing != serving",
  "Nvidia NIM chat nvidia/nemotron-3.5-bolt-e4b",
  "LUC-NIM-1000-0446"
 ],
 "C6-R102": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "pruneHealthObservations",
  "authorized NIM serving probe + served-model attestation for this model (no firing in this lane); listing/consumer refs verified offline, listing != serving",
  "Nvidia NIM chat poolside/laguna-xs-2.1",
  "LUC-NIM-1000-0447"
 ],
 "C6-R103": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "pruneHealthObservations",
  "exact prerequisite: authorized NIM serving probe + served-model attestation for nano-omni (firing lane owns, this lane no firing); true P203",
  "Nvidia NIM chat nvidia/nemotron-3-nano-omni-30b-a3b-reasoning",
  "LUC-NIM-1000-0448"
 ],
 "C6-R104": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "pruneHealthObservations",
  "exact prerequisite: authorized NIM serving probe + served-model attestation for super-vl-120b (firing lane owns); true P204; C1 slot reuses C2 adjudication 08a5216",
  "Nvidia NIM chat nvidia/nemotron-3.5-super-vl-120b-a12b",
  "LUC-NIM-1000-0449"
 ],
 "C6-R105": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "pruneHealthObservations",
  "authorized NIM serving probe + served-model attestation for this model (no firing in this lane); listing/consumer refs verified offline, listing != serving; content registry_id nvidia-nim-chat-gemma-4-31b-it mismatches calls/prompt nvidia-nim-chat-gemma-4-31b (pinned in probe)",
  "Nvidia NIM chat google/gemma-4-31b-it",
  "LUC-NIM-1000-0450"
 ],
 "C6-R106": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "pruneHealthObservations",
  "authorized NIM serving probe + served-model attestation for this model (no firing in this lane); listing/consumer refs verified offline, listing != serving",
  "Nvidia NIM chat meta/muse-glimmer-30b",
  "LUC-NIM-1000-0451"
 ],
 "C6-R107": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "pruneHealthObservations",
  "exact prerequisite: authorized NIM serving probe + served-model attestation for glm-5.3-flash (firing lane owns, this lane no firing); true P207",
  "Nvidia NIM chat z-ai/glm-5.3-flash",
  "LUC-NIM-1000-0452"
 ],
 "C6-R108": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "custom-connectors/custom.legacy-cloudflare/CONNECTOR.md",
  "Cloudflare",
  "RETIRED v1 agent in little-people/v1-rejected; exact prerequisite to reopen = Zack un-retire decision",
  "ATLAS v1 agent RETIRED",
  "LUC-NIM-1000-0453"
 ],
 "C6-R109": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "custom-connectors/custom.legacy-cloudflare/CONNECTOR.md",
  "Cloudflare",
  "RETIRED v1 agent in little-people/v1-rejected; exact prerequisite to reopen = Zack un-retire decision",
  "BEACON v1 agent RETIRED",
  "LUC-NIM-1000-0454"
 ],
 "C6-R110": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "custom-connectors/custom.legacy-cloudflare/CONNECTOR.md",
  "Cloudflare",
  "RETIRED v1 agent in little-people/v1-rejected; exact prerequisite to reopen = Zack un-retire decision",
  "CINDER v1 agent RETIRED",
  "LUC-NIM-1000-0455"
 ],
 "C6-R111": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "custom-connectors/custom.legacy-cloudflare/CONNECTOR.md",
  "Cloudflare",
  "RETIRED v1 DUNE: exact prerequisite to reopen = Zack un-retire decision; true P135",
  "DUNE v1 agent RETIRED",
  "LUC-NIM-1000-0456"
 ],
 "C6-R112": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "custom-connectors/custom.legacy-cloudflare/CONNECTOR.md",
  "Cloudflare",
  "RETIRED v1 agent in little-people/v1-rejected; exact prerequisite to reopen = Zack un-retire decision",
  "FABLE v1 agent RETIRED",
  "LUC-NIM-1000-0457"
 ],
 "C6-R114": [
  "DISPROVEN",
  "integrated",
  "custom-connectors/custom.legacy-cloudflare/CONNECTOR.md",
  "Cloudflare",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "GATE gateway agent v2",
  "LUC-NIM-1000-0459"
 ],
 "C6-R115": [
  "DISPROVEN",
  "integrated",
  "apploop-wiring/keeper/config.json",
  "command_argv",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing source-anchor anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "KEEPER local-ops agent v2",
  "LUC-NIM-1000-0460"
 ],
 "C6-R118": [
  "DISPROVEN",
  "integrated",
  "black-box/forge/page-ledger/page_ledger.rs",
  "Deterministic",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "FORGE builder agent v2",
  "LUC-NIM-1000-0463"
 ],
 "C6-R120": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "palantour-read/pt-oracle-audit/lanes/lane-d/pt-oracle/src/lib.rs",
  "test_byte_span_out_of_bounds",
  "exact prerequisite: recover + hash-pin PALANTOUR repomix pack (only REPOMIX-READ paste in custody); true P276",
  "PALANTOUR repomix pack (Oct 6 recovery)",
  "LUC-NIM-1000-0465"
 ],
 "C6-R121": [
  "DISPROVEN",
  "integrated",
  "wreck/wreck-canon/src/lib.rs",
  "policy_derives_from_canon",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Wreck deterministic change governor (live repo)",
  "LUC-NIM-1000-0466"
 ],
 "C6-R122": [
  "DISPROVEN",
  "integrated",
  "palantour-read/pt-oracle-audit/lanes/lane-d/pt-oracle/src/lib.rs",
  "test_byte_span_out_of_bounds",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "PALANTOUR crates restored live (gis)",
  "LUC-NIM-1000-0467"
 ],
 "C6-R123": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-core/src/lib.rs",
  "hash_bytes",
  "exact prerequisite: git custody landing of span-recovered pt-core source + per-row acceptance suite + wired consumer (source present non-git, prior repomix-only blocker DISPROVEN); true P099",
  "pt-core blake2b CAS + receipts + ternary kernel",
  "LUC-NIM-1000-0468"
 ],
 "C6-R124": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-ledger/src/lib.rs",
  "checkpoint_tamper_detected",
  "git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN)",
  "pt-ledger append-only hash-linked signed ledger",
  "LUC-NIM-1000-0469"
 ],
 "C6-R125": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-absurd/src/lib.rs",
  "test_dedup_key_content_addressed",
  "git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN)",
  "pt-absurd durable DAG executor (Snowball queue)",
  "LUC-NIM-1000-0470"
 ],
 "C6-R126": [
  "PROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-oracle/src/lib.rs",
  "test_byte_span_out_of_bounds",
  "git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN); candidate_patch corrupt as supplied (git apply --check fails), not applied",
  "pt-oracle evidence gating (candidate to proven)",
  "LUC-NIM-1000-0471"
 ],
 "C6-R127": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-percyphon/src/lib.rs",
  "deterministic",
  "git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN)",
  "pt-percyphon deterministic identity engine",
  "LUC-NIM-1000-0472"
 ],
 "C6-R128": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-decent/src/lib.rs",
  "test_verify_rejects_bad_sig",
  "git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN)",
  "pt-decent DeCENT JNI crypto core",
  "LUC-NIM-1000-0473"
 ],
 "C6-R129": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-coin/src/lib.rs",
  "aggregated_range_proof_rejects_tampered_commitment",
  "git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN)",
  "pt-coin CLSAG ring-signature coin",
  "LUC-NIM-1000-0474"
 ],
 "C6-R130": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-semantic/src/lib.rs",
  "COLLECTED_RESEARCH",
  "git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN)",
  "pt-semantic SemanticBox encoder/decoder + oracle gate",
  "LUC-NIM-1000-0475"
 ],
 "C6-R131": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-ghost/src/lib.rs",
  "construction",
  "git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN)",
  "pt-ghost agent (JA3, mail_tm, impersonate, credentials)",
  "LUC-NIM-1000-0476"
 ],
 "C6-R132": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-mcp/src/lib.rs",
  "is_expired",
  "git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN)",
  "pt-mcp MCP tool registry + canvas + sessions",
  "LUC-NIM-1000-0477"
 ],
 "C6-R133": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-council/src/lib.rs",
  "approval_threshold_math",
  "BUILD content malformed JSON (unparseable as supplied, pinned in probe); prerequisite: parseable BUILD content for this slot; inherited exact blocker: git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN)",
  "pt-council verdict machinery",
  "LUC-NIM-1000-0478"
 ],
 "C6-R134": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-db/src/lib.rs",
  "atomic_consensus_update",
  "git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN)",
  "pt-db database layer (SurrealDB + redb + memmap2)",
  "LUC-NIM-1000-0479"
 ],
 "C6-R135": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-reticulum/src/lib.rs",
  "test_announce_invalid_key_length",
  "git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN)",
  "pt-reticulum minimal RNS client",
  "LUC-NIM-1000-0480"
 ],
 "C6-R136": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-truecrypto/SPEC.md",
  "TrueCrypto \u2014 3\u00d73 Ternary Cryptographic Cube (SPEC)",
  "git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN)",
  "pt-truecrypto (12 sub-crates, 2nd-largest crate dir)",
  "LUC-NIM-1000-0481"
 ],
 "C6-R137": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "longtail/mine/cl0wnCar69_p1nkSoC/DeCENT_CHAMELEON_PERCYPHON.md",
  "BEAT 3 \u2014 THE CHAMELEON NODE: DeCENT \u00d7 Percyphon \u00d7 Reticulum",
  "recover/hash-pin cl0wnCar69 canonical snapshot + model licence/hash (no local source in bounded search)",
  "cl0wnCar69_p1nkSoC Android on-device LLM app",
  "LUC-NIM-1000-0482"
 ],
 "C6-R138": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "palantour-read/pt-oracle-audit/lanes/lane-d/pt-oracle/src/lib.rs",
  "test_byte_span_out_of_bounds",
  "git custody + per-crate coverage table vs current graph/memory contracts (scaffolds recovered, hypergraph manifest-only UNKNOWN)",
  "PALANTOUR scaffold crates (named as if built)",
  "LUC-NIM-1000-0483"
 ],
 "C6-R139": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "pruneHealthObservations",
  "authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving",
  "Exchange key: NVIDIA NIM",
  "LUC-NIM-1000-0484"
 ],
 "C6-R140": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "pruneHealthObservations",
  "authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving",
  "Exchange key: DeepSeek",
  "LUC-NIM-1000-0485"
 ],
 "C6-R141": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "pruneHealthObservations",
  "authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving",
  "Exchange key: Groq",
  "LUC-NIM-1000-0486"
 ],
 "C6-R142": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "pruneHealthObservations",
  "authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving",
  "Exchange key: Cerebras",
  "LUC-NIM-1000-0487"
 ],
 "C6-R143": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "pruneHealthObservations",
  "authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving",
  "Exchange key: Mistral",
  "LUC-NIM-1000-0488"
 ],
 "C6-R144": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "pruneHealthObservations",
  "authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving",
  "Exchange key: Cohere",
  "LUC-NIM-1000-0489"
 ],
 "C6-R145": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "pruneHealthObservations",
  "authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving",
  "Exchange key: OpenRouter",
  "LUC-NIM-1000-0490"
 ],
 "C6-R146": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "pruneHealthObservations",
  "authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving",
  "Exchange key: ai-router (failover pool)",
  "LUC-NIM-1000-0491"
 ],
 "C6-R147": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "pruneHealthObservations",
  "authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving",
  "Exchange key: Cloudflare Workers AI (via lucidota-ai proxy)",
  "LUC-NIM-1000-0492"
 ],
 "C6-R148": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "pruneHealthObservations",
  "authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving",
  "Exchange key: Friendli",
  "LUC-NIM-1000-0493"
 ],
 "C6-R149": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "pruneHealthObservations",
  "authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving",
  "Exchange key: Zen / OpenCode",
  "LUC-NIM-1000-0494"
 ],
 "C6-R150": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "pruneHealthObservations",
  "RETIRE tombstone gpt-oss-20b EOL in worker.js; prerequisite to reopen: newer verified evidence + Zack-approved lifecycle transition",
  "Nvidia NIM chat openai/gpt-oss-20b (DEAD 2026-11-21)",
  "LUC-NIM-1000-0495"
 ],
 "C6-R151": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "pruneHealthObservations",
  "authorized serving probe + served-model attestation (no firing in this lane); exact model in matrix+register verified, listing != serving",
  "Exchange proven: NIM google/gemma-4-31b-it (inference)",
  "LUC-NIM-1000-0496"
 ],
 "C6-R152": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "pruneHealthObservations",
  "authorized serving probe + served-model attestation (no firing in this lane); exact model in matrix+register verified, listing != serving",
  "Exchange proven: Groq qwen/qwen3.8-27b (inference)",
  "LUC-NIM-1000-0497"
 ],
 "C6-R153": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "pruneHealthObservations",
  "authorized serving probe + served-model attestation (no firing in this lane); exact model in matrix+register verified, listing != serving",
  "Exchange proven: Cerebras qwen-3.8-27b (inference)",
  "LUC-NIM-1000-0498"
 ],
 "C6-R154": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "pruneHealthObservations",
  "authorized serving probe + served-model attestation (no firing in this lane); exact model in matrix+register verified, listing != serving",
  "Exchange proven: Mistral ministral-14b-latest (inference)",
  "LUC-NIM-1000-0499"
 ],
 "C6-R160": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "pruneHealthObservations",
  "authorized serving probe + served-model attestation (no firing in this lane); matrix+register verified; content registry_id mismatches calls.csv (pinned)",
  "Exchange proven: OpenRouter baidu/ernie-5.5-flash-preview:free (inference)",
  "LUC-NIM-1000-0505"
 ],
 "C6-R161": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "indy-reads/src/lib.rs",
  "vcs_clean",
  "recover donor model/schema/manifest + provenance, then bind existing policy/selection contracts (no bound local source, bounded search)",
  "Indy polycareer treelite routing gate (candidate organelle)",
  "LUC-NIM-1000-0506"
 ],
 "C6-R162": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "indy-reads/src/lib.rs",
  "vcs_clean",
  "recover donor model/schema/manifest + provenance, then bind existing policy/selection contracts (no bound local source, bounded search)",
  "Indy polycareer role-router (candidate organelle)",
  "LUC-NIM-1000-0507"
 ],
 "C6-R164": [
  "PROVEN",
  "integrated",
  "full-send/wo-200/wo031-fixture/src/main.rs",
  "landlock_abi_version",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; no candidate_patch supplied - existing test/function anchor verified",
  "Landlock self-restriction fixture harness (WO-031)",
  "LUC-NIM-1000-0509"
 ],
 "C6-R165": [
  "PROVEN",
  "integrated",
  "filtertest/src/main.rs",
  "SeccompAction",
  "residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence; candidate_patch corrupt as supplied (git apply --check fails), not applied - existing source-anchor anchor verified instead",
  "seccomp self-test filter binary (filtertest)",
  "LUC-NIM-1000-0510"
 ],
 "C6-R166": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "pouw-mesh/rs/src/property.rs",
  "merkle_proofs_reject_tampering",
  "git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN)",
  "Property-based invariant tests (pouw-mesh)",
  "LUC-NIM-1000-0511"
 ],
 "C6-R167": [
  "DISPROVEN",
  "integrated",
  "rust-audit/rs/src/bin/enrich-graphs-rs.rs",
  "merge_nodes_never_regresses_status",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Dev-graph enrichment + master graph builder (enrich-graphs-rs)",
  "LUC-NIM-1000-0512"
 ],
 "C6-R168": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "panopticon/round3-scratch/subcanopy-guard/src/subcanopy_guard/normalize.py",
  "_classify_base64_encoding",
  "Zack licence/adoption decision for foreign vendored AGPL-3.0 subcanopy-guard; do not vendor-merge",
  "Indirect prompt-injection scanner (Subcanopy Guard) \u2014 FOREIGN, AGPL-3.0",
  "LUC-NIM-1000-0513"
 ],
 "C6-R169": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "panopticon/round12-append.py",
  "---- DEFS: (slug, repo, sev, header, register-body-markdown) ----",
  "git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN)",
  "Panopticon defect-graph ingest (round12-append)",
  "LUC-NIM-1000-0514"
 ],
 "C6-R170": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-core/src/policy.rs",
  "eviction_removes_oldest_lowest_priority",
  "Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA) + git custody landing",
  "ready_queue",
  "LUC-NIM-1000-0515"
 ],
 "C6-R171": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer2/tests/workflow2.rs",
  "check11_predicate_on_unknown_port_rejected",
  "Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA) + git custody landing",
  "workflow_spec_v2_typed_port_graph_validation",
  "LUC-NIM-1000-0516"
 ],
 "C6-R172": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer2/src/workflow.rs",
  "validate_with_policy_record",
  "recover 7 workflow fixture originals (migration tests 1/3, 2 NotFound) + Louisiana merge-target/git custody decision",
  "workflow_spec_v1_and_v1_to_v2_conversion",
  "LUC-NIM-1000-0517"
 ],
 "C6-R173": [
  "PROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer2/src/lib.rs",
  "provenance_graph_rejects_ungrounded_nodes_and_detects_contradictions",
  "operator gate ontology: ontology.rs labels client ring C-25 vs ratified C-25=Cypher/CO-25=client; Zack decision required + non-git recovered custody",
  "ontology_compilation_go50_d25_c25",
  "LUC-NIM-1000-0518"
 ],
 "C6-R174": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer2/src/graph.rs",
  "duplicate_node_rejected_not_overwritten",
  "Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA) + git custody landing",
  "provenance_graph",
  "LUC-NIM-1000-0519"
 ],
 "C6-R175": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-runtime/src/tests.rs",
  "ra09_unauthorized_contest_records_nothing",
  "Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA) + git custody landing",
  "system1_engine_intake_routing",
  "LUC-NIM-1000-0520"
 ],
 "C6-R178": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-runtime/src/memory_adapters.rs",
  "corrupt_for_test",
  "Zack merge-target decision for recovered Louisiana tree + git custody landing; model returned no claims (CUSTODY_BLOCKED, excerpt-bound); evidence_deref.rs absent from recovered luci2ota-runtime (memory_adapters present)",
  "runtime_memory_adapters_and_evidence_deref",
  "LUC-NIM-1000-0523"
 ],
 "C6-R179": [
  "DISPROVEN",
  "integrated",
  "aggravated-98-wave2/louisiana-recovered/src/crates/router-empirical/tests/store_tests.rs",
  "missing_observations_are_a_queryable_set_difference",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control-test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "empirical_intent_observation_store",
  "LUC-NIM-1000-0524"
 ],
 "C6-R181": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/router-core/src/bandit.rs",
  "cooling_arm_loses_to_eligible_but_is_never_excluded",
  "recover + hash-pin canonical owner source tree (top-level absent bounded; recovered copies identity unadjudicated) + Louisiana merge decision",
  "router_core_decision_engine",
  "LUC-NIM-1000-0525"
 ],
 "C6-R182": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/router-capindex/src/lib.rs",
  "sql_candidates_by_tag",
  "recover + hash-pin canonical owner source tree (top-level absent bounded; recovered copies identity unadjudicated) + Louisiana merge decision",
  "capability_index_retrieval",
  "LUC-NIM-1000-0526"
 ],
 "C6-R184": [
  "DISPROVEN",
  "integrated",
  "babel/src/checker.rs",
  "block_ids",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control-test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "babel_metamorphic_verification_gate",
  "LUC-NIM-1000-0528"
 ],
 "C6-R185": [
  "DISPROVEN",
  "integrated",
  "aggravated-98-wave2/louisiana-recovered/src/crates/graphapp/src/runtime.rs",
  "apply_mutations_and_rank",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "graphapp_adaptive_runtime_and_actor_engine",
  "LUC-NIM-1000-0529"
 ],
 "C6-R186": [
  "DISPROVEN",
  "integrated",
  "aggravated-98-wave2/louisiana-recovered/src/crates/graphapp/src/anytime.rs",
  "anytime_landmark_astar_with_scratch",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing test/function anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "graphapp_graph_kernels_focal_anytime_dzig",
  "LUC-NIM-1000-0530"
 ],
 "C6-R187": [
  "DISPROVEN",
  "integrated",
  "aggravated-98-wave2/louisiana-recovered/src/crates/graphapp/src/merge.rs",
  "mark_failed",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control-test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "graphapp_merge_and_permission_grants",
  "LUC-NIM-1000-0531"
 ],
 "C6-R188": [
  "DISPROVEN",
  "integrated",
  "aggravated-98-wave2/louisiana-recovered/src/crates/lowland/src/claim.rs",
  "regression_adv_lowland_01_rejects_whitespace_claim_and_empty_pin",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control-test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "lowland_boundary_enforcement",
  "LUC-NIM-1000-0532"
 ],
 "C6-R189": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-bin/src/store.rs",
  "ds09_utf8_casefold_snippet_limit_zero_and_token_index_tamper_defense",
  "Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA) + git custody landing",
  "luci2ota_bin_encrypted_sqlite_store",
  "LUC-NIM-1000-0533"
 ],
 "C6-R190": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-bin/src/babel_bridge.rs",
  "check_solver_equivariance",
  "Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA) + git custody landing",
  "luci2ota_bin_node_server_and_cli",
  "LUC-NIM-1000-0534"
 ],
 "C6-R191": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-core/src/canon.rs",
  "write_canonical_value",
  "Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA) + git custody landing",
  "core_primitives_evidence_hlc_lifecycle_working_set",
  "LUC-NIM-1000-0535"
 ],
 "C6-R192": [
  "DISPROVEN",
  "integrated",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-forge/src/recommend.rs",
  "recommend_node_profile",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing test/function anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "forge_deployment_recommendation",
  "LUC-NIM-1000-0536"
 ],
 "C6-R193": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer3/src/lib.rs",
  "capability_lease_enforces_scope_expiry_tamper_and_revocation",
  "custody: source only in aggravated-98-wave2/louisiana-recovered (not git); layer3 lib tests verified 6/6 2026-12-24; prerequisite: canonical tree + git custody decision",
  "layer3_default_deny_and_capability_lease_broker",
  "LUC-NIM-1000-0537"
 ],
 "C6-R194": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer4/src/lib.rs",
  "docforge_separates_human_and_machine_recall_and_fails_on_dangling_xref",
  "Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA) + git custody landing",
  "docforge_manual_compilation",
  "LUC-NIM-1000-0538"
 ],
 "C6-R195": [
  "DISPROVEN",
  "integrated",
  "full-send/wo-screenshot/README.md",
  "WO-SCREENSHOT \u2014 Perception-verification two-step for screenshot lanes",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "chimney-etl staged ETL pipeline (extract\u2192parse\u2192stage\u2192embed\u2192graph\u2192retrieve over corpus inputs, 15 etl-wire assembly phases)",
  "LUC-NIM-1000-0539"
 ],
 "C6-R196": [
  "DISPROVEN",
  "integrated",
  "full-send/projects/krampus-chimney/chimney-etl/organelle-core-adapter/src/lib.rs",
  "adapter_rejects_wrong_typed_fanout_output",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control-test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "etl-exchange: source-event identity / exchange format for ETL records",
  "LUC-NIM-1000-0540"
 ],
 "C6-R197": [
  "DISPROVEN",
  "integrated",
  "full-send/projects/krampus-chimney/chimney-etl/etl-retrieve/src/cli.rs",
  "usage_error",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control-test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "etl-retrieve: retrieval over the ETL graph/FTS store",
  "LUC-NIM-1000-0541"
 ],
 "C6-R198": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/krampus-chimney/chimney-etl/etl-lint/src/lib.rs",
  "unknown_key_rejected_in_each_section_and_top_level",
  "true P198=Row90 NIM other ids, registry listing!=serving; seed permutation corrected, adjudicated TRUE row; exact prerequisite: authorized live serving probe (firing lane, no firing here); canonical round2 C1-R198 still firing-lane",
  "etl-guard / etl-lint / etl-scrub / etl-custody / etl-lineage / etl-monitor / etl-digest / etl-schema: pipeline governance stages (validation, linting, scrubbing, custody chain, lineage, monitoring, digest, schema)",
  "LUC-NIM-1000-0542"
 ],
 "C6-R199": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/krampus-chimney/chimney-etl/cf-embed/src/main.rs",
  "implementation",
  "authorized live embed serving probe for cf-embed/nv-embed/fb-embed + lane-equivalence acceptance (no firing in this lane); source present in krampus-chimney git, interchangeability DISPROVEN on supplied snippets, listing != serving",
  "etl-embed family: three interchangeable embedding lanes (cf-embed Cloudflare, nv-embed NVIDIA, fb-embed fallback) + merge-embeddings + etl-load-embeddings (arrow rows)",
  "LUC-NIM-1000-0543"
 ],
 "C6-R200": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/krampus-chimney/chimney-etl/etl-arrow/src/lib.rs",
  "etl_arrow_error_suggestion_present",
  "true P200=Row100 NIM nemotron-3.5-lightning in registry, serving UNKNOWN; seed permutation corrected, adjudicated TRUE row; exact prerequisite: authorized live serving probe (firing lane, no firing here); canonical round2 C1-R200 still firing-lane",
  "etl-duck / etl-arrow / etl-graph / etl-er / etl-epic / etl-native / etl-bounded-io / etl-harness / etl-sources: DuckDB export, Arrow conversion, graph build, entity resolution, epic grouping, native store, bounded IO, test harness, source registry",
  "LUC-NIM-1000-0544"
 ],
 "C6-R201": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/krampus-chimney/chimney-etl/chimney/src/determinism.rs",
  "run_determinism_proof",
  "exact prerequisite: recover + hash-pin canonical owner source tree (top-level absent bounded; copies elsewhere identity unadjudicated)",
  "chimney CLI + ingest / ingest-bin / ingest-etl: corpus ingestion binaries",
  "LUC-NIM-1000-0545"
 ],
 "C6-R202": [
  "DISPROVEN",
  "integrated",
  "polymath-factory/work-r1/exchange-rs-probe/exchange-core/tests/envelope_wire_repro.rs",
  "wire_ordered_envelope_verifies",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "exchange-rs-probe: AI-provider adapter probing with claim semantics (which lane claims which provider), HTTP timeout/status classification, ballot over probe results",
  "LUC-NIM-1000-0546"
 ],
 "C6-R203": [
  "DISPROVEN",
  "integrated",
  "polymath-factory/work-r1/organeyes/src/ingest.rs",
  "missing_file_is_e_io",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control-test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "organeyes: work-order wave dispatcher gated on verified receipts + prerequisites (file/state based, no lease)",
  "LUC-NIM-1000-0547"
 ],
 "C6-R204": [
  "DISPROVEN",
  "integrated",
  "polymath-factory/work-r1/organeyes-oneshot/src/main.rs",
  "exit_code_contract_documented",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "organeyes analytics (oneshot): graph leverage analysis - betweenness, articulation points, layer SPOF, blast radius, leverage chains, with ternary verdict discipline (unverified edge => leverage UNKNOWN, not sourced)",
  "LUC-NIM-1000-0548"
 ],
 "C6-R205": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "full-throttle/ontology/slot4-contracts/validate.py",
  "check_reservation_exactly_one_target_and_holder",
  "git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN)",
  "GO ontology contract validator, dual implementation: Python oracle (slot4-contracts/validate.py) and Rust port (validator-rs) with JCS canonical JSON + sha256",
  "LUC-NIM-1000-0549"
 ],
 "C6-R206": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "full-throttle/recursive-repr/src/store.rs",
  "unknown_graph_rejected",
  "git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN)",
  "recursive-repr: canonical recursive graph representation - MicroGraph with deterministic content id over atoms/patterns/opaque nodes",
  "LUC-NIM-1000-0550"
 ],
 "C6-R207": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "full-throttle/micrographs/src/main.rs",
  "multirel_bench",
  "git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN)",
  "micrographs: allocation-counted graph representation benchmark (BitAdj vs EdgeList vs petgraph-style), custom GlobalAlloc counter",
  "LUC-NIM-1000-0551"
 ],
 "C6-R208": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "full-throttle/muse-run/extract.py",
  "static_label_text",
  "git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN)",
  "muse-run experiment pipeline: conversation-context extraction, static/selection/delta event labelling, embedding + LLM prediction, sealed-label scoring, prospective trial",
  "LUC-NIM-1000-0552"
 ],
 "C6-R209": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "full-throttle/hypertimeline/backfill-2026-11-28/backfill_run.py",
  "sources_fingerprint",
  "git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN)",
  "hypertimeline backfill/merge tooling (2026-11-28): projection build/diff, dedup by chunk hash, provenance closure recompute",
  "LUC-NIM-1000-0553"
 ],
 "C6-R210": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "full-throttle/retrieval-causal-work/benchmark.py",
  "hybrid_rank",
  "git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN)",
  "retrieval-causal-work: retrieval arm comparison (FTS vs cosine vs graph-rank vs hybrid) + causal screen",
  "LUC-NIM-1000-0554"
 ],
 "C6-R211": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "full-throttle/not-chaos-data/pipeline.py",
  "tails_and_stats",
  "git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN)",
  "not-chaos pipeline: graph descendant/chaos statistics with matched null models (nullA/nullB) and synthetic-history generator",
  "LUC-NIM-1000-0555"
 ],
 "C6-R212": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "full-throttle/ledger-repair/test_append_concurrency.py",
  "test_concurrency",
  "git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN)",
  "ledger-repair: ledger torn-append/interleave healing with concurrency tests",
  "LUC-NIM-1000-0556"
 ],
 "C6-R214": [
  "DISPROVEN",
  "integrated",
  "full-send/brief-lint-rules/src/main.rs",
  "show_variable_flags_analytic_without_requirement",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing test/function anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "brief-lint: lane-brief linter enforcing forbidden git ops / brief structure (shell)",
  "LUC-NIM-1000-0558"
 ],
 "C6-R215": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "full-send/wo-200/wo-batch-fixtures/src/bin/wo105.rs",
  "relationship",
  "per-crate/per-harness acceptance + git custody landing; aggregate/scratch/evidence tree != verified",
  "wo-200 fixture/audit binary fleet: ~90 single-WO Rust binaries (validators, archive enumerators, hash tools, register imports, scheduler prototype)",
  "LUC-NIM-1000-0559"
 ],
 "C6-R216": [
  "DISPROVEN",
  "integrated",
  "full-send/wo-screenshot/README.md",
  "WO-SCREENSHOT \u2014 Perception-verification two-step for screenshot lanes",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "krx-scheduler (BONUS ground): in-memory scraper interval scheduler with success/failure state + JSON round-trip",
  "LUC-NIM-1000-0560"
 ],
 "C6-R217": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "polymath-factory/diff-pagerank/src/lib.rs",
  "dangling_count",
  "true P217=Row162 Indy polycareer, no bound source; seed permutation corrected, adjudicated TRUE row; exact prerequisite: recover donor model/schema/manifest + provenance then bind policy/selection contracts; canonical round2 C1-R217 still firing-lane",
  "diff-pagerank / sheaf-h1 / knife-tracker-recovery / go50-redteam / bench-smoke (polymath small experiments): differential pagerank, sheaf H1 protocol implementation, knife-tracker recovery code, GO-50 redteam probes, graphapp bench smoke",
  "LUC-NIM-1000-0561"
 ],
 "C6-R235": [
  "DISPROVEN",
  "integrated",
  "compute/burn.py",
  "_pipeline_dryrun_governor",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing test/function anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Burn engine (sustained parallel dispatch supervisor under measured ceilings)",
  "LUC-NIM-1000-0562"
 ],
 "C6-R236": [
  "DISPROVEN",
  "integrated",
  "compute/pipeline/flags.py",
  "DEPRECATED (2026-10-10, rust-audit converter B): ported to Rust at",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Pipeline feature flags + global kill switch",
  "LUC-NIM-1000-0563"
 ],
 "C6-R237": [
  "DISPROVEN",
  "integrated",
  "compute/pipeline/allocate.py",
  "_sweep_expired_locked",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control-test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Tiered quota allocator with TTL reservations, idempotency, fairness caps, kill-and-replay log",
  "LUC-NIM-1000-0564"
 ],
 "C6-R238": [
  "DISPROVEN",
  "integrated",
  "compute/pipeline/workorder.py",
  "_validate_typed_work_order",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Work-order structural parser (plain text -> lucidota-sched/1#typed-work-order)",
  "LUC-NIM-1000-0565"
 ],
 "C6-R239": [
  "DISPROVEN",
  "integrated",
  "compute/pipeline/partition.py",
  "_pinned_default_prompt_ref",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Deterministic partition/group of goals into T3 units and T2 bundles",
  "LUC-NIM-1000-0566"
 ],
 "C6-R240": [
  "DISPROVEN",
  "integrated",
  "compute/pipeline/worker.py",
  "sanitize_or_reject",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control-test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Worker runtime: tier envelopes + supervised single-unit execution with sealed attempt receipts",
  "LUC-NIM-1000-0567"
 ],
 "C6-R241": [
  "DISPROVEN",
  "integrated",
  "compute/pipeline/driver_guards.py",
  "refuse_unmeasured",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control-test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Pipeline driver CLI (dry-run / shadow / live batch-compile pipeline)",
  "LUC-NIM-1000-0568"
 ],
 "C6-R242": [
  "DISPROVEN",
  "integrated",
  "compute/pipeline/checks.py",
  "_oracle_fail",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control-test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Deterministic tier check ops (PIPE-007)",
  "LUC-NIM-1000-0569"
 ],
 "C6-R243": [
  "DISPROVEN",
  "integrated",
  "compute/pipeline/retry.py",
  "read_dead_letters",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Fixed per-class retry policy + dead-letter",
  "LUC-NIM-1000-0570"
 ],
 "C6-R244": [
  "DISPROVEN",
  "integrated",
  "compute/pipeline/shadow.py",
  "_refuse_nonregular_path",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing negative-control-test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Shadow plan builder + divergence comparator (PIPE-010)",
  "LUC-NIM-1000-0571"
 ],
 "C6-R245": [
  "DISPROVEN",
  "integrated",
  "compute/pipeline/dispatch.py",
  "verify_gate_receipts",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Enforced canary dispatch gate with kill drill + reconcile (PIPE-011)",
  "LUC-NIM-1000-0572"
 ],
 "C6-R246": [
  "DISPROVEN",
  "integrated",
  "compute/pipeline/falsification.py",
  "_canonical_production_log",
  "model CUSTODY_BLOCKED excerpt-bound; full source + existing test anchor present in owner tree; residual UNKNOWN: per-row acceptance suite + wired consumer beyond source presence",
  "Tamper-evident falsification log with witness pin + proof-ledger anchor (pipeline module)",
  "LUC-NIM-1000-0573"
 ]
}

CITE_PINNED = {"C6-R102", "C6-R104", "C6-R134", "C6-R138", "C6-R178",
               "C6-R179", "C6-R181", "C6-R191", "C6-R193", "C6-R203"}
PATCH_PINNED = {"C6-R074", "C6-R097", "C6-R126", "C6-R165"}
UNPARSEABLE = {"C6-R133"}
REGISTRY_PINNED = {"C6-R105"}  # content registry_id has -it suffix vs calls/prompt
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
    if len(T) != 125: errs.append(f"table={len(T)} != 125")
    if Counter(v[1] for v in T.values()) != Counter({"integrated": 41, "integrated-blocker-receipt": 84}):
        errs.append(f"status split {Counter(v[1] for v in T.values())} != 41/84")
    if Counter(v[0] for v in T.values()) != Counter({"DISPROVEN": 118, "PROVEN": 6, "UNKNOWN": 1}):
        errs.append(f"adjudication split {Counter(v[0] for v in T.values())} != 118/6/1")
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
            ("manifest row", int(man[jid]["registry_row"]) == int(slot["row"])),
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
            if cid in UNPARSEABLE:
                errs.append(f"{cid} unparseable pin stale: content now parses, re-adjudicate")
            if c.get("job_id") != jid: errs.append(f"{cid} content job_id {c.get('job_id')}")
            if c.get("registry_id") != calls[jid]["full_registry_id"] and cid not in REGISTRY_PINNED:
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
    print(f"slots=125 (C6 BUILD) statuses={dict(Counter(v[1] for v in T.values()))} "
          f"adjudication={dict(Counter(v[0] for v in T.values()))}")
    print(f"checks={checks} errors={len(errs)}")
    for e in errs: print("ERR", e)
    sys.exit(1 if errs else 0)
