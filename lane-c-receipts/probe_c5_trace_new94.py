#!/usr/bin/env python3
"""C5 TRACE adjudication probe: 94 new usable slots (199 usable TRACE at
snapshot minus 105 already integrated). No NIM fired; reads quarantine +
staged prompts + ledger + live source only. Cargo deferred: MemAvailable
<800MB build floor at probe time; python probe is the test artifact.

Binding (permutation caution): every slot bound by job id through records
that must agree -- ledger source_job/row/owner, calls.csv
registry_row/full_registry_id/kind, binding-manifest registry_row +
bound_request_sha256 (recomputed over staged bytes), staged prompt
"Job ID:" + Registry identity JSON (row/registry_id/owner), and content
job_id/registry_id (pinned exception C5-R160 registry mismatch).
Adjudication vs full local source, trace/transport-equivalence angle:
per slot a transport anchor and a source-mechanism anchor must both be
present in current source; every model claim citation must resolve to a
real file with an in-range line span. Excerpt-bound CUSTODY_BLOCKED
verdicts resolved against full source are DISPROVEN; live-serving /
custody / operator / licence prerequisites stay blocker-receipts with
exact blocker text. Integrated NIM rows 99/100/103/104/107 additionally
require serving evidence already in quarantine (usable completions for
that exact model; no new firing).
Usage: probe_c5_trace_new94.py [--self-test]
"""
import csv, hashlib, json, re, sys
from collections import Counter
from pathlib import Path
W = Path.home() / "workspace"
THIRD = W / "nim-third-1000-2026-12-24"
# call_id -> [adjudication, status, transport_file, transport_anchor,
#             source_file, source_anchor, blocker_or_residual]
T = {
 "C5-R070": [
  "PROVEN",
  "integrated",
  "litebox-organelle-host/src/tarball.rs",
  "build_guest_tar",
  "litebox-organelle-host/src/tarball.rs",
  "build_guest_tar",
  ""
 ],
 "C5-R071": [
  "PROVEN",
  "integrated-blocker-receipt",
  "litebox-organelle-host/src/organelle_impl.rs",
  "std::process::Command::new(host_bin)",
  "litebox-organelle-host/src/organelle_impl.rs",
  "std::process::Command::new(host_bin)",
  "litebox_shim_linux path dep does not compile (E0433 path::Arg, outside owner); fix import/pin then run nim296_rows66_71 cargo test"
 ],
 "C5-R073": [
  "PROVEN",
  "integrated",
  "canon/src/context.rs",
  "pub fn build",
  "canon/src/context.rs",
  "pl_state()",
  "residual: production deployment key custody Zack-gated (row74, test-key only)"
 ],
 "C5-R074": [
  "PROVEN",
  "integrated",
  "canon/src/deploy.rs",
  "verify_manifest",
  "canon/src/deploy.rs",
  "verify_manifest",
  "residual: production deployment key custody Zack-gated (test-key only)"
 ],
 "C5-R075": [
  "PROVEN",
  "integrated",
  "canon/src/organelle.rs",
  "CanonOrganelle",
  "canon/src/organelle.rs",
  "CanonOrganelle",
  "residual: production deployment key custody Zack-gated (row74)"
 ],
 "C5-R080": [
  "PROVEN",
  "integrated",
  "absurd-leadtime/src/lib.rs",
  "enqueued_ts",
  "absurd-leadtime/src/lib.rs",
  "enqueued_ts",
  ""
 ],
 "C5-R081": [
  "DISPROVEN",
  "integrated",
  "evidence-desk-v03/evidence-desk-engine/src/engine.ts",
  "Verdict",
  "evidence-desk-v03/evidence-desk-engine/src/engine.ts",
  "Verdict",
  "model CUSTODY_BLOCKED DISPROVEN: engine.ts present in full; runtime deps as row82"
 ],
 "C5-R082": [
  "PROVEN",
  "integrated-blocker-receipt",
  "evidence-desk-v03/evidence-desk-engine/src/sota.ts",
  "jaccard",
  "evidence-desk-v03/evidence-desk-engine/src/wink.ts",
  "winkProfile",
  "install evidence-desk-engine deps (network npm install, node_modules absent) then vitest run; source present, runtime unexecuted"
 ],
 "C5-R083": [
  "UNKNOWN",
  "integrated",
  "manualforge/src/main.rs",
  "clause_set",
  "manualforge/src/main.rs",
  "cmd_clauses",
  "residual UNKNOWN: manual_law_engine name linkage absent in full manualforge source; clause machinery verified"
 ],
 "C5-R084": [
  "UNKNOWN",
  "integrated",
  "manualforge/src/main.rs",
  "SectionMeta",
  "manualforge/src/main.rs",
  "sha256_digest",
  "residual UNKNOWN: tier1_manual_generator name absent in full manualforge source; generator machinery verified via C1 tests"
 ],
 "C5-R085": [
  "DISPROVEN",
  "integrated",
  "manualforge/src/main.rs",
  "wsig1",
  "manualforge/src/main.rs",
  "wsig_verify_bytes",
  "model excerpt-bound DISPROVEN: wsig1 signing present in full manualforge source"
 ],
 "C5-R086": [
  "DISPROVEN",
  "integrated",
  "manualforge/src/main.rs",
  "cmd_clauses",
  "manualforge/src/main.rs",
  "typed clause extraction",
  "model excerpt-bound DISPROVEN: cmd_clauses present in full manualforge source"
 ],
 "C5-R090": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "MODEL_MISMATCH",
  "custom-connectors/custom.legacy-nvidia-nim/CONNECTOR.md",
  "integrate.api.nvidia.com",
  "authorized NIM serving probe + served-model attestation for this model (no firing in this lane); listing/consumer refs verified offline, listing != serving"
 ],
 "C5-R091": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "/opt/hatch/connectors/github/CONNECTOR.md",
  "github status",
  "/opt/hatch/connectors/github/CONNECTOR.md",
  "github status",
  "live connector status probe outside lane authorization (no live probe in this lane); connector custody/docs verified offline"
 ],
 "C5-R092": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "/opt/hatch/connectors/google_drive/CONNECTOR.md",
  "connect_url",
  "/opt/hatch/connectors/google_drive/CONNECTOR.md",
  "connect_url",
  "live connector status probe outside lane authorization (no live probe in this lane); connector custody/docs verified offline"
 ],
 "C5-R093": [
  "PROVEN",
  "integrated",
  "full-take/build-v4.py",
  "FAILED-verification-mismatch",
  "full-take/build-v4.py",
  "FAILED-verification-mismatch",
  ""
 ],
 "C5-R094": [
  "PROVEN",
  "integrated",
  "wave8-custody/cm/lucidota-cm-runtime/README.md",
  "receipt-bearing",
  "wave8-custody/cm/lucidota-cm-runtime/README.md",
  "receipt-bearing",
  "residual: reference bundle only, not Rust host/production (model DISPROVEN claim correct)"
 ],
 "C5-R095": [
  "PROVEN",
  "integrated",
  "wave8-custody/cm/lucidota-cm-runtime/cm.py",
  "ttl_seconds",
  "wave8-custody/cm/lucidota-cm-runtime/cm.py",
  "ttl_seconds",
  ""
 ],
 "C5-R096": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "wave8-custody/cm/lucidota-cm-runtime/organelles/cognitive-multiplex.manifest.json",
  "cognitive-multiplex",
  "wave8-custody/cm/lucidota-cm-runtime/organelles/cognitive-multiplex.manifest.json",
  "cognitive-multiplex",
  "inventory has 32 entries not claimed 38; completeness of 38-organelle manifest unproven"
 ],
 "C5-R097": [
  "PROVEN",
  "integrated",
  "capability-registry/src/bin/serve.rs",
  "capreg-serve",
  "capability-registry/src/bin/serve.rs",
  "capreg-serve",
  ""
 ],
 "C5-R098": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "organelles/crates/organelle-host/src/lib.rs",
  "not_found",
  "organelles/crates/organelle-host/src/lib.rs",
  "not_found",
  "custody: owner UNKNOWN in registry; no 2026-10-27 live-run receipt in litebox receipts ledger; prerequisite identify owner + recover/hash-pin receipt"
 ],
 "C5-R099": [
  "PROVEN",
  "integrated",
  "exchange/worker.js",
  "nvidia/nemotron-3.5-super-vl-120b-a12b",
  "custom-connectors/custom.legacy-nvidia-nim/CONNECTOR.md",
  "integrate.api.nvidia.com",
  "serving evidence: quarantine CALIBRATE+TRACE usable super-vl-120b completions (existing, no new firing)"
 ],
 "C5-R100": [
  "PROVEN",
  "integrated",
  "exchange/worker.js",
  "nvidia/nemotron-3.5-lightning-30b-a3b",
  "custom-connectors/custom.legacy-nvidia-nim/CONNECTOR.md",
  "integrate.api.nvidia.com",
  "serving evidence: quarantine TRACE usable lightning completions"
 ],
 "C5-R101": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "nvidia/nemotron-3.5-bolt-e4b",
  "custom-connectors/custom.legacy-nvidia-nim/CONNECTOR.md",
  "integrate.api.nvidia.com",
  "authorized NIM serving probe + served-model attestation for this model (no firing in this lane); listing/consumer refs verified offline, listing != serving"
 ],
 "C5-R102": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "poolside/laguna-xs-2.1",
  "custom-connectors/custom.legacy-nvidia-nim/CONNECTOR.md",
  "integrate.api.nvidia.com",
  "authorized NIM serving probe + served-model attestation for this model (no firing in this lane); listing/consumer refs verified offline, listing != serving"
 ],
 "C5-R103": [
  "PROVEN",
  "integrated",
  "exchange/worker.js",
  "MODEL_MISMATCH",
  "custom-connectors/custom.legacy-nvidia-nim/CONNECTOR.md",
  "integrate.api.nvidia.com",
  "serving evidence: quarantine TRACE usable nano-omni completions; residual: model absent from worker.js listing (matrix+register only)"
 ],
 "C5-R104": [
  "PROVEN",
  "integrated",
  "exchange/worker.js",
  "nvidia/nemotron-3.5-super-vl-120b-a12b",
  "custom-connectors/custom.legacy-nvidia-nim/CONNECTOR.md",
  "integrate.api.nvidia.com",
  "serving evidence: quarantine CALIBRATE+TRACE usable super-vl-120b completions"
 ],
 "C5-R105": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "google/gemma-4-31b-it",
  "custom-connectors/custom.legacy-nvidia-nim/CONNECTOR.md",
  "integrate.api.nvidia.com",
  "authorized NIM serving probe + served-model attestation for this model (no firing in this lane); listing/consumer refs verified offline, listing != serving"
 ],
 "C5-R106": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "exchange/worker.js",
  "MODEL_MISMATCH",
  "custom-connectors/custom.legacy-nvidia-nim/CONNECTOR.md",
  "integrate.api.nvidia.com",
  "authorized NIM serving probe + served-model attestation for this model (no firing in this lane); listing/consumer refs verified offline, listing != serving"
 ],
 "C5-R107": [
  "PROVEN",
  "integrated",
  "exchange/worker.js",
  "z-ai/glm-5.3-flash",
  "custom-connectors/custom.legacy-nvidia-nim/CONNECTOR.md",
  "integrate.api.nvidia.com",
  "serving evidence: quarantine CALIBRATE usable glm-5.3-flash completions"
 ],
 "C5-R108": [
  "PROVEN",
  "integrated-blocker-receipt",
  "little-people/v1-rejected/atlas/STACK.md",
  "ATLAS",
  "little-people/v2/TEARDOWN-RECEIPT.md",
  "teardown",
  "RETIRED v1 agent in little-people/v1-rejected; exact prerequisite to reopen = Zack un-retire decision"
 ],
 "C5-R109": [
  "PROVEN",
  "integrated-blocker-receipt",
  "little-people/v1-rejected/beacon/STACK.md",
  "BEACON",
  "little-people/v2/TEARDOWN-RECEIPT.md",
  "teardown",
  "RETIRED v1 agent in little-people/v1-rejected; exact prerequisite to reopen = Zack un-retire decision"
 ],
 "C5-R110": [
  "PROVEN",
  "integrated-blocker-receipt",
  "little-people/v1-rejected/cinder/STACK.md",
  "CINDER",
  "little-people/v2/TEARDOWN-RECEIPT.md",
  "teardown",
  "RETIRED v1 agent in little-people/v1-rejected; exact prerequisite to reopen = Zack un-retire decision"
 ],
 "C5-R112": [
  "PROVEN",
  "integrated-blocker-receipt",
  "little-people/v1-rejected/fable/STACK.md",
  "FABLE",
  "little-people/v2/TEARDOWN-RECEIPT.md",
  "teardown",
  "RETIRED v1 agent in little-people/v1-rejected; exact prerequisite to reopen = Zack un-retire decision"
 ],
 "C5-R114": [
  "DISPROVEN",
  "integrated",
  "little-people/v2/gate/STACK.md",
  "GATE",
  "little-people/v2/gate/worker.js",
  "fetch",
  "model CUSTODY_BLOCKED was excerpt-bound; GATE v2 source in little-people/v2/gate, live deploy not probed"
 ],
 "C5-R124": [
  "PROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-ledger/Cargo.toml",
  "consensus",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-ledger/src/lib.rs",
  "verify_sig",
  "git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN)"
 ],
 "C5-R125": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-absurd/Cargo.toml",
  "pt-absurd",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-absurd/src/lib.rs",
  "DEDUP_WINDOW_HOURS",
  "git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN)"
 ],
 "C5-R126": [
  "PROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-oracle/Cargo.toml",
  "pt-oracle",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-oracle/src/lib.rs",
  "GenreSuggestion",
  "git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN)"
 ],
 "C5-R127": [
  "PROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-percyphon/Cargo.toml",
  "percyphon_engine",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-percyphon/src/lib.rs",
  "percyphon_engine",
  "git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN)"
 ],
 "C5-R128": [
  "PROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-decent/Cargo.toml",
  "pt-decent",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-decent/src/lib.rs",
  "Java_com_pinksoc_pink_SoC_69_decnet_DecentNode_verify",
  "git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN)"
 ],
 "C5-R129": [
  "PROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-coin/Cargo.toml",
  "pt-coin",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-coin/src/lib.rs",
  "CLSAG",
  "git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN)"
 ],
 "C5-R130": [
  "PROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-semantic/Cargo.toml",
  "description",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-semantic/src/lib.rs",
  "SemanticBox",
  "git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN)"
 ],
 "C5-R131": [
  "PROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-ghost/Cargo.toml",
  "impersonation",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-ghost/src/lib.rs",
  "emulation_for",
  "git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN)"
 ],
 "C5-R132": [
  "PROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-mcp/Cargo.toml",
  "pt-mcp",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-mcp/src/lib.rs",
  "server_version",
  "git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN)"
 ],
 "C5-R133": [
  "PROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-council/Cargo.toml",
  "pt-council",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-council/src/lib.rs",
  "approval_threshold",
  "git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN)"
 ],
 "C5-R134": [
  "PROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-db/Cargo.toml",
  "memmap2",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-db/src/lib.rs",
  "atomic_consensus_update",
  "git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN)"
 ],
 "C5-R135": [
  "PROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-reticulum/Cargo.toml",
  "pt-reticulum",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-reticulum/src/lib.rs",
  "build_signed_packet",
  "git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN)"
 ],
 "C5-R136": [
  "PROVEN",
  "integrated-blocker-receipt",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-truecrypto/SPEC.md",
  "GRAPHYNALYSIS",
  "full-send/projects/palantour/recovered-pack/PALANTOUR/crates/pt-truecrypto/SPEC.md",
  "GRAPHYNALYSIS",
  "git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN)"
 ],
 "C5-R137": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "longtail/mine/cl0wnCar69_p1nkSoC/DeCENT_CHAMELEON_PERCYPHON.md",
  "DeCENT",
  "longtail/mine/cl0wnCar69_p1nkSoC/DeCENT_CHAMELEON_PERCYPHON.md",
  "DeCENT",
  "recover/hash-pin cl0wnCar69 canonical snapshot + model licence/hash (no local source in bounded search)"
 ],
 "C5-R138": [
  "DISPROVEN",
  "integrated-blocker-receipt",
  "palantour-read/REPOMIX-READ-2026-11-20.md",
  "pt-hindsight",
  "palantour-read/pt-oracle-audit/lanes/lane-d/pt-oracle/src/lib.rs",
  "PALANTOUR",
  "git custody + per-crate coverage table vs current graph/memory contracts (scaffolds recovered, hypergraph manifest-only UNKNOWN)"
 ],
 "C5-R139": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "exchange/docs/provider-matrix-w5.csv",
  "nvidia",
  "exchange/register-batch.jsonl",
  "nvidia",
  "authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving"
 ],
 "C5-R140": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "exchange/docs/provider-matrix-w5.csv",
  "deepseek",
  "exchange/register-batch.jsonl",
  "deepseek",
  "authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving"
 ],
 "C5-R141": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "exchange/docs/provider-matrix-w5.csv",
  "groq",
  "exchange/register-batch.jsonl",
  "groq",
  "authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving"
 ],
 "C5-R142": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "exchange/docs/provider-matrix-w5.csv",
  "cerebras",
  "exchange/register-batch.jsonl",
  "cerebras",
  "authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving"
 ],
 "C5-R143": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "exchange/docs/provider-matrix-w5.csv",
  "mistral",
  "exchange/register-batch.jsonl",
  "mistral",
  "authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving"
 ],
 "C5-R144": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "exchange/docs/provider-matrix-w5.csv",
  "cohere",
  "exchange/register-batch.jsonl",
  "cohere",
  "authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving"
 ],
 "C5-R145": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "exchange/docs/provider-matrix-w5.csv",
  "openrouter",
  "exchange/register-batch.jsonl",
  "openrouter",
  "authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving"
 ],
 "C5-R146": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "exchange/docs/provider-matrix-w5.csv",
  "ai-router",
  "exchange/register-batch.jsonl",
  "ai-router",
  "authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving"
 ],
 "C5-R147": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "exchange/docs/provider-matrix-w5.csv",
  "cloudflare",
  "exchange/register-batch.jsonl",
  "cloudflare",
  "authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving"
 ],
 "C5-R148": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "exchange/docs/provider-matrix-w5.csv",
  "friendli",
  "exchange/register-batch.jsonl",
  "friendli",
  "authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving"
 ],
 "C5-R149": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "exchange/docs/provider-matrix-w5.csv",
  "zen",
  "exchange/register-batch.jsonl",
  "zen",
  "authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving"
 ],
 "C5-R150": [
  "PROVEN",
  "integrated-blocker-receipt",
  "exchange/docs/provider-matrix-w5.csv",
  "openai/gpt-oss-20b",
  "exchange/register-batch.jsonl",
  "openai/gpt-oss-20b",
  "RETIRE tombstone gpt-oss-20b EOL in worker.js; prerequisite to reopen: newer verified evidence + Zack-approved lifecycle transition"
 ],
 "C5-R151": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "exchange/docs/provider-matrix-w5.csv",
  "google/gemma-4-31b-it",
  "exchange/register-batch.jsonl",
  "google/gemma-4-31b-it",
  "authorized serving probe + served-model attestation (no firing in this lane); exact model in matrix+register verified, listing != serving"
 ],
 "C5-R152": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "exchange/docs/provider-matrix-w5.csv",
  "qwen/qwen3.8-27b",
  "exchange/register-batch.jsonl",
  "qwen/qwen3.8-27b",
  "authorized serving probe + served-model attestation (no firing in this lane); exact model in matrix+register verified, listing != serving"
 ],
 "C5-R153": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "exchange/docs/provider-matrix-w5.csv",
  "qwen-3.8-27b",
  "exchange/register-batch.jsonl",
  "qwen-3.8-27b",
  "authorized serving probe + served-model attestation (no firing in this lane); exact model in matrix+register verified, listing != serving"
 ],
 "C5-R154": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "exchange/docs/provider-matrix-w5.csv",
  "ministral-14b-latest",
  "exchange/register-batch.jsonl",
  "ministral-14b-latest",
  "authorized serving probe + served-model attestation (no firing in this lane); exact model in matrix+register verified, listing != serving"
 ],
 "C5-R155": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "exchange/docs/provider-matrix-w5.csv",
  "command-r7b-12-2024",
  "exchange/register-batch.jsonl",
  "command-r7b-12-2024",
  "authorized serving probe + served-model attestation (no firing in this lane); exact model in matrix+register verified, listing != serving"
 ],
 "C5-R156": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "exchange/docs/provider-matrix-w5.csv",
  "@cf/google/gemma-4-26b-a4b-it",
  "exchange/register-batch.jsonl",
  "@cf/google/gemma-4-26b-a4b-it",
  "authorized serving probe + served-model attestation (no firing in this lane); exact model in matrix+register verified, listing != serving"
 ],
 "C5-R157": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "exchange/docs/provider-matrix-w5.csv",
  "nvidia/nemotron-3-embed-1b",
  "exchange/register-batch.jsonl",
  "nvidia/nemotron-3-embed-1b",
  "authorized serving probe + served-model attestation (no firing in this lane); exact model in matrix+register verified, listing != serving"
 ],
 "C5-R158": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "exchange/docs/provider-matrix-w5.csv",
  "@cf/baai/bge-base-en-v1.5",
  "exchange/register-batch.jsonl",
  "@cf/baai/bge-base-en-v1.5",
  "authorized serving probe + served-model attestation (no firing in this lane); exact model in matrix+register verified, listing != serving"
 ],
 "C5-R159": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "exchange/docs/provider-matrix-w5.csv",
  "ai-router",
  "exchange/register-batch.jsonl",
  "ai-router",
  "authorized serving probe + served-model attestation (no firing in this lane); exact model in matrix+register verified, listing != serving"
 ],
 "C5-R160": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "exchange/docs/provider-matrix-w5.csv",
  "baidu/ernie-5.5-flash-preview:free",
  "exchange/register-batch.jsonl",
  "baidu/ernie-5.5-flash-preview:free",
  "authorized serving probe + served-model attestation (no firing in this lane); matrix+register verified; content registry_id mismatches calls.csv (pinned)"
 ],
 "C5-R161": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "indy-reads/src/lib.rs",
  "pub fn report",
  "apploop-wiring/indy-reads-ui/config.json",
  "app_dir",
  "recover donor model/schema/manifest + provenance, then bind existing policy/selection contracts (no bound local source, bounded search)"
 ],
 "C5-R162": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "indy-reads/src/lib.rs",
  "vcs_clean",
  "apploop-wiring/indy-reads-ui/config.json",
  "probes",
  "recover donor model/schema/manifest + provenance, then bind existing policy/selection contracts (no bound local source, bounded search)"
 ],
 "C5-R164": [
  "PROVEN",
  "integrated",
  "full-send/wo-200/wo031-fixture/src/main.rs",
  "landlock_restrict_self",
  "full-send/wo-200/wo031-fixture/src/main.rs",
  "landlock_restrict_self",
  ""
 ],
 "C5-R165": [
  "PROVEN",
  "integrated",
  "filtertest/Cargo.toml",
  "seccompiler",
  "filtertest/src/main.rs",
  "SYS_exit_group",
  ""
 ],
 "C5-R166": [
  "PROVEN",
  "integrated-blocker-receipt",
  "pouw-mesh/rs/Cargo.toml",
  "pouw-mesh",
  "pouw-mesh/rs/src/property.rs",
  "conservation_holds_for_all_op_sequences",
  "git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN)"
 ],
 "C5-R167": [
  "PROVEN",
  "integrated",
  "rust-audit/rs/src/bin/enrich-graphs-rs.rs",
  "merge_nodes",
  "rust-audit/rs/src/bin/enrich-graphs-rs.rs",
  "merge_nodes",
  ""
 ],
 "C5-R168": [
  "PROVEN",
  "integrated-blocker-receipt",
  "panopticon/round3-scratch/subcanopy-guard/src/subcanopy_guard/density.py",
  "_IMPERATIVE_VERBS",
  "panopticon/round3-scratch/subcanopy-guard/src/subcanopy_guard/scanner.py",
  "discontinuity_config",
  "Zack licence/adoption decision for foreign vendored AGPL-3.0 subcanopy-guard; do not vendor-merge"
 ],
 "C5-R169": [
  "PROVEN",
  "integrated-blocker-receipt",
  "panopticon/round12-append.py",
  "claim_id",
  "panopticon/round12-append.py",
  "claim_id",
  "git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN)"
 ],
 "C5-R170": [
  "PROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-core/src/policy.rs",
  "allows_immediate",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-core/src/policy.rs",
  "allows_immediate",
  "Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA) + git custody landing"
 ],
 "C5-R171": [
  "PROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer2/src/workflow2.rs",
  "max_ai_bps",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer2/src/workflow2.rs",
  "max_ai_bps",
  "Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA) + git custody landing"
 ],
 "C5-R172": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer2/examples/migrate_workflows.rs",
  "receipts/before-typed-dag/workflows/",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer2/src/workflow.rs",
  "deterministic",
  "recover 7 workflow fixture originals (migration tests 1/3, 2 NotFound) + Louisiana merge-target/git custody decision"
 ],
 "C5-R173": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer2/src/lib.rs",
  "certified_only",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer2/src/ontology.rs",
  "Client (C-25",
  "operator gate ontology: ontology.rs labels client ring C-25 vs ratified C-25=Cypher/CO-25=client; Zack decision required + non-git recovered custody"
 ],
 "C5-R174": [
  "PROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer2/src/graph.rs",
  "find_contradictions",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-layer2/src/graph.rs",
  "find_contradictions",
  "Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA) + git custody landing"
 ],
 "C5-R175": [
  "PROVEN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-runtime/src/router.rs",
  "KeyRegistry",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-runtime/src/router.rs",
  "KeyRegistry",
  "Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA) + git custody landing"
 ],
 "C5-R178": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-runtime/src/memory_adapters.rs",
  "InMemoryCas",
  "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-runtime/src/memory_adapters.rs",
  "InMemoryEventLog",
  "Zack merge-target decision for recovered Louisiana tree + git custody landing; model returned no claims (CUSTODY_BLOCKED, excerpt-bound); evidence_deref.rs absent from recovered luci2ota-runtime (memory_adapters present)"
 ],
 "C5-R179": [
  "PROVEN",
  "integrated",
  "aggravated-98-wave2/louisiana-recovered/src/crates/router-empirical/src/lib.rs",
  "verification",
  "aggravated-98-wave2/louisiana-recovered/src/crates/router-empirical/src/store.rs",
  "IntentExists",
  "residual UNKNOWN: wired consumer beyond recovered source + C1 cargo 12 passed"
 ],
 "C5-R181": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/router-core/src/bandit.rs",
  "UcbLiteOracleCompat",
  "aggravated-98-wave2/louisiana-recovered/src/crates/router-core/src/decision.rs",
  "DroppedUnavailable",
  "recover + hash-pin canonical owner source tree (top-level absent bounded; recovered copies identity unadjudicated) + Louisiana merge decision"
 ],
 "C5-R182": [
  "UNKNOWN",
  "integrated-blocker-receipt",
  "aggravated-98-wave2/louisiana-recovered/src/crates/router-capindex/src/lib.rs",
  "TypeExpr::parse",
  "aggravated-98-wave2/louisiana-recovered/src/crates/router-capindex/src/main.rs",
  "run_query",
  "recover + hash-pin canonical owner source tree (top-level absent bounded; recovered copies identity unadjudicated) + Louisiana merge decision"
 ],
 "C5-R184": [
  "DISPROVEN",
  "integrated",
  "babel/src/checker.rs",
  "Verdict",
  "babel/src/checker.rs",
  "Verdict",
  "model CUSTODY_BLOCKED excerpt-bound; full babel source present; residual acceptance suite/wired consumer UNKNOWN"
 ],
 "C5-R185": [
  "PROVEN",
  "integrated",
  "aggravated-98-wave2/louisiana-recovered/src/crates/graphapp/src/backend.rs",
  "process_range",
  "aggravated-98-wave2/louisiana-recovered/src/crates/graphapp/src/runtime.rs",
  "AdaptiveGraphRuntime",
  "residual UNKNOWN: acceptance suite + wired consumer beyond recovered source"
 ],
 "C5-R187": [
  "PROVEN",
  "integrated",
  "aggravated-98-wave2/louisiana-recovered/src/crates/graphapp/src/merge.rs",
  "enforce_permissions",
  "aggravated-98-wave2/louisiana-recovered/src/crates/graphapp/src/merge.rs",
  "enforce_permissions",
  "residual UNKNOWN: acceptance suite + wired consumer beyond recovered source"
 ],
 "C5-R188": [
  "DISPROVEN",
  "integrated",
  "aggravated-98-wave2/louisiana-recovered/src/crates/lowland/src/claim.rs",
  "validate_claim",
  "aggravated-98-wave2/louisiana-recovered/src/crates/lowland/src/claim.rs",
  "validate_claim",
  "model CUSTODY_BLOCKED excerpt-bound; full lowland source present; residual acceptance/wired consumer UNKNOWN"
 ]
}
KNOWN = {"C5-R160": "registry"}
SERVING = {"C5-R099": "nvidia/nemotron-3.5-super-vl-120b-a12b",
            "C5-R100": "nvidia/nemotron-3.5-lightning-30b-a3b",
            "C5-R103": "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning",
            "C5-R104": "nvidia/nemotron-3.5-super-vl-120b-a12b",
            "C5-R107": "z-ai/glm-5.3-flash"}
def load():
    led = list(csv.DictReader(open(W / "nim-2000-2026-12-24/integration-ledger.csv")))
    by_call = {r["call_id"]: r for r in led if r["cycle"] == "5"}
    calls = {r["id"]: r for r in csv.DictReader(open(THIRD / "calls.csv"))}
    man = {j["id"]: j for j in json.load(open(THIRD / "binding-manifest.json"))["jobs"]}
    qs_list = [json.loads(l) for l in open(THIRD / "quarantine/results.jsonl")]
    qs = {q["id"]: q for q in qs_list}
    return by_call, calls, man, qs, qs_list
def resolve(f, man_paths):
    if not f: return None
    p = Path(f)
    if p.is_absolute() and p.exists(): return p
    if (W / f).exists(): return W / f
    for mp in man_paths:
        if mp.endswith("/" + f) or Path(mp).name == Path(f).name:
            return W / mp
    for pre in ("aggravated-98-wave2/louisiana-recovered/src/",
                "custom-connectors/custom.legacy-cloudflare/"):
        if (W / pre / f).exists(): return W / pre / f
    return None
def check(row_override=None, anchor_override=None):
    errs, checks = [], 0
    by_call, calls, man, qs, qs_list = load()
    checks += 2
    if len(T) != 94: errs.append(f"table={len(T)} != 94")
    if Counter(v[1] for v in T.values()) != Counter({"integrated": 28, "integrated-blocker-receipt": 66}):
        errs.append(f"status split {Counter(v[1] for v in T.values())} != 28/66")
    usable_models = Counter(q["model_requested"] for q in qs_list if q.get("usable"))
    for cid, (adj, status, tf, ta, sf, sa, note) in sorted(T.items()):
        slot = by_call.get(cid); checks += 1
        if not slot: errs.append(f"{cid} not in ledger C5"); continue
        jid = slot["source_job"]; q = qs.get(jid); checks += 1
        if not q or q["kind"] != "TRACE" or not q["usable"] or q["finish_reason"] != "stop":
            errs.append(f"{cid} {jid} not usable TRACE in quarantine"); continue
        raw = (THIRD / "staged" / f"{jid}.json").read_bytes()
        staged = json.loads(raw)
        prompt = "\n\n".join(m["content"] for m in staged["messages"])
        m = re.search(r"Registry identity.*?\n?(\{.*?\})\nRow-specific", prompt, re.S)
        reg = json.loads(m.group(1)) if m else {}
        row = row_override if (row_override and cid == sorted(T)[0]) else int(slot["row"])
        for name, ok in [
            ("staged sha", hashlib.sha256(raw).hexdigest() == man[jid]["bound_request_sha256"]),
            ("prompt job id", f"Job ID: {jid}" in prompt),
            ("prompt row", reg.get("row") == row),
            ("prompt registry", reg.get("registry_id") == calls[jid]["full_registry_id"]),
            ("prompt owner", reg.get("owner") == slot["owner"]),
            ("calls row", int(calls[jid]["registry_row"]) == int(slot["row"])),
            ("calls kind", calls[jid]["kind"] == "TRACE"),
            ("manifest row", man[jid]["registry_row"] == int(slot["row"])),
            ("ledger cycle/angle", slot["cycle"] == "5" and slot["angle"].startswith("trace")),
        ]:
            checks += 1
            if not ok: errs.append(f"{cid} {jid} binding: {name}")
        man_paths = [s["path"] for s in man[jid].get("sources", [])]
        try:
            c = json.loads(q["content"]); checks += 2
            if c.get("job_id") != jid: errs.append(f"{cid} content job_id {c.get('job_id')}")
            if c.get("registry_id") != calls[jid]["full_registry_id"] and KNOWN.get(cid) != "registry":
                errs.append(f"{cid} content registry mismatch (unpinned)")
            for cl in c.get("claims") or []:
                f = cl.get("cited_file"); checks += 1
                if not f: continue
                rp = resolve(f, man_paths)
                if rp is None or not rp.exists():
                    errs.append(f"{cid} cited file unresolved {f}"); continue
                a, b = cl.get("start_line"), cl.get("end_line")
                if isinstance(a, int) and isinstance(b, int):
                    n = sum(1 for _ in open(rp, errors="ignore"))
                    checks += 1
                    if not (1 <= a <= b <= n + 5):
                        errs.append(f"{cid} citation range {a}-{b} vs {f} lines={n}")
        except Exception as e:
            checks += 1; errs.append(f"{cid} content unparseable: {e}")
        if anchor_override and cid == sorted(T)[0]: sa = anchor_override
        for name, path, anchor in [("transport", tf, ta), ("source", sf, sa)]:
            checks += 1
            p = Path(path) if Path(path).is_absolute() else W / path
            if not p.exists() or anchor.lower() not in p.read_text(errors="ignore").lower():
                errs.append(f"{cid} {name} anchor missing: {anchor!r} in {path}")
        checks += 1
        if status == "integrated-blocker-receipt" and not note:
            errs.append(f"{cid} blocker-receipt without exact blocker")
        if cid in SERVING:
            checks += 1
            if usable_models[SERVING[cid]] < 1:
                errs.append(f"{cid} no quarantine serving evidence for {SERVING[cid]}")
    # special discriminators
    checks += 3
    if (W / "evidence-desk-v03/evidence-desk-engine/node_modules").exists():
        errs.append("R082 node_modules now present: deps blocker stale, re-adjudicate")
    if "manual_law_engine" in (W / "manualforge/src/main.rs").read_text(errors="ignore"):
        errs.append("R083 manual_law_engine now present: residual stale, re-adjudicate")
    if (W / "aggravated-98-wave2/louisiana-recovered/src/crates/luci2ota-runtime/src/evidence_deref.rs").exists():
        errs.append("R178 evidence_deref.rs now present: blocker stale, re-adjudicate")
    return checks, errs
if __name__ == "__main__":
    if "--self-test" in sys.argv:
        _, e1 = check(row_override=999)
        _, e2 = check(anchor_override="ANCHOR_THAT_DOES_NOT_EXIST_XYZ")
        assert any("prompt row" in e for e in e1), e1
        assert any("source anchor" in e for e in e2), e2
        print("self-test PASS: permuted row binding and bogus anchor both detected")
    checks, errs = check()
    print(f"slots=94 new usable TRACE statuses={dict(Counter(v[1] for v in T.values()))} "
          f"adjudication={dict(Counter(v[0] for v in T.values()))}")
    print(f"checks={checks} errors={len(errs)}")
    for e in errs: print("ERR", e)
    sys.exit(1 if errs else 0)
