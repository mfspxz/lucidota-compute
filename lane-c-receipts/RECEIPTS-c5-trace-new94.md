# C5 TRACE integration receipt — new 94 usable slots (2026-12-24)

No NIM fired. Snapshot: nim-third-1000 quarantine/results.jsonl TRACE usable=199
(lightning 104, nano-omni 87, super-vl-120b 8; TRACE attempted 212, error 13),
minus 105 C5 already integrated (80 integrated + 25 blocker-receipt) = 94 new
queued-existing slots, rows 70-188 with gaps. Binding re-verified per slot by
job id across ledger source_job, calls.csv registry_row/full_registry_id/kind,
binding-manifest registry_row + bound_request_sha256 (recomputed over staged
bytes), staged prompt Job ID + Registry identity (row/registry_id/owner), and
content job_id/registry_id — 0 row mismatches; pinned exception C5-R160 content
registry_id mismatch. All 94 contents parse as JSON; no candidate_patch in any.

Adjudication vs full local source, trace/transport-equivalence angle: transport
anchor + source-mechanism anchor per slot in current source, every model claim
citation resolves to a real file with in-range line span. Probe:
`lane-c-receipts/probe_c5_trace_new94.py --self-test` — 2054 checks, 0 errors,
negative controls (permuted row, bogus anchor) detected. Cargo not run:
MemAvailable ~419MB < 800MB build floor at probe time.

Result: 28 integrated + 66 integrated-blocker-receipt = 94 slots.
Adjudication 46 PROVEN / 9 DISPROVEN / 39 UNKNOWN.

Notable: excerpt-bound CUSTODY_BLOCKED DISPROVEN against full source for
R081/R085/R086/R114/R184/R188 (engine.ts, wsig1, cmd_clauses, GATE v2 in
little-people/v2/gate, babel, lowland all present). NIM rows R099/R100/R103/
R104/R107 integrated on serving evidence already in quarantine (usable
completions for super-vl-120b/lightning/nano-omni/glm-5.3-flash; no new
firing) + worker/matrix consumer refs; other model/exchange rows remain
UNKNOWN blocker-receipts (listing != serving). R083/R084 integrated UNKNOWN:
manual_law_engine/tier1_manual_generator names absent in full manualforge
source, clause/generator machinery verified. Retired v1 R108-R112 and dead
gpt-oss-20b R150 are tombstone blocker-receipts (Zack un-retire/lifecycle).
Palantour pt-* and Louisiana recovered rows are custody/merge blocker-receipts
except R179/R184/R185/R187/R188 following C1 integrated precedent.

| slot | job | name | adjudication | status | blocker/residual |
|---|---|---|---|---|---|
| C5-R070 | LUC-NIM-1000-0126 | guest_tarball_build | PROVEN | integrated |  |
| C5-R071 | LUC-NIM-1000-0127 | litebox_host_organelle | PROVEN | integrated-blocker-receipt | litebox_shim_linux path dep does not compile (E0433 path::Arg, outside owner); fix import/pin then run nim296_rows66_71 cargo test |
| C5-R073 | LUC-NIM-1000-0129 | context_receipt | PROVEN | integrated | residual: production deployment key custody Zack-gated (row74, test-key only) |
| C5-R074 | LUC-NIM-1000-0130 | signed_deployment_identity_manifest | PROVEN | integrated | residual: production deployment key custody Zack-gated (test-key only) |
| C5-R075 | LUC-NIM-1000-0131 | canon_organelle | PROVEN | integrated | residual: production deployment key custody Zack-gated (row74) |
| C5-R080 | LUC-NIM-1000-0132 | leadtime_analytics | PROVEN | integrated |  |
| C5-R081 | LUC-NIM-1000-0133 | deterministic_claim_checker | DISPROVEN | integrated | model CUSTODY_BLOCKED DISPROVEN: engine.ts present in full; runtime deps as row82 |
| C5-R082 | LUC-NIM-1000-0134 | text_comparison_lenses_and_calibration | PROVEN | integrated-blocker-receipt | install evidence-desk-engine deps (network npm install, node_modules absent) then vitest run; source present, runtime unexecuted |
| C5-R083 | LUC-NIM-1000-0135 | manual_law_engine | UNKNOWN | integrated | residual UNKNOWN: manual_law_engine name linkage absent in full manualforge source; clause machinery verified |
| C5-R084 | LUC-NIM-1000-0136 | tier1_manual_generator | UNKNOWN | integrated | residual UNKNOWN: tier1_manual_generator name absent in full manualforge source; generator machinery verified via C1 tests |
| C5-R085 | LUC-NIM-1000-0137 | manual_signing_wsig1 | DISPROVEN | integrated | model excerpt-bound DISPROVEN: wsig1 signing present in full manualforge source |
| C5-R086 | LUC-NIM-1000-0138 | clause_extraction_cli | DISPROVEN | integrated | model excerpt-bound DISPROVEN: cmd_clauses present in full manualforge source |
| C5-R090 | LUC-NIM-1000-0139 | Nvidia NIM chat other model IDs | UNKNOWN | integrated-blocker-receipt | authorized NIM serving probe + served-model attestation for this model (no firing in this lane); listing/consumer refs verified offline, listing != serving |
| C5-R091 | LUC-NIM-1000-0140 | GitHub MCP connector | UNKNOWN | integrated-blocker-receipt | live connector status probe outside lane authorization (no live probe in this lane); connector custody/docs verified offline |
| C5-R092 | LUC-NIM-1000-0141 | Google Drive connector | UNKNOWN | integrated-blocker-receipt | live connector status probe outside lane authorization (no live probe in this lane); connector custody/docs verified offline |
| C5-R093 | LUC-NIM-1000-0142 | full-take graph v4 | PROVEN | integrated |  |
| C5-R094 | LUC-NIM-1000-0143 | LUCIDOTA-CM reference bundle 2026-10-25 | PROVEN | integrated | residual: reference bundle only, not Rust host/production (model DISPROVEN claim correct) |
| C5-R095 | LUC-NIM-1000-0144 | CM-001 Rust implementation (local) | PROVEN | integrated |  |
| C5-R096 | LUC-NIM-1000-0145 | CM 38 organelles: manifest inventory | DISPROVEN | integrated-blocker-receipt | inventory has 32 entries not claimed 38; completeness of 38-organelle manifest unproven |
| C5-R097 | LUC-NIM-1000-0146 | capreg-serve (Unix socket query surface) | PROVEN | integrated |  |
| C5-R098 | LUC-NIM-1000-0147 | organelle-host live run 2026-10-27 | UNKNOWN | integrated-blocker-receipt | custody: owner UNKNOWN in registry; no 2026-10-27 live-run receipt in litebox receipts ledger; prerequisite identify owner + recover/hash-pin receipt |
| C5-R099 | LUC-NIM-1000-0148 | Nvidia NIM chat nvidia/nemotron-3.5-super-vl-120b-a12b | PROVEN | integrated | serving evidence: quarantine CALIBRATE+TRACE usable super-vl-120b completions (existing, no new firing) |
| C5-R100 | LUC-NIM-1000-0149 | Nvidia NIM chat nvidia/nemotron-3.5-lightning-30b-a3b | PROVEN | integrated | serving evidence: quarantine TRACE usable lightning completions |
| C5-R101 | LUC-NIM-1000-0150 | Nvidia NIM chat nvidia/nemotron-3.5-bolt-e4b | UNKNOWN | integrated-blocker-receipt | authorized NIM serving probe + served-model attestation for this model (no firing in this lane); listing/consumer refs verified offline, listing != serving |
| C5-R102 | LUC-NIM-1000-0151 | Nvidia NIM chat poolside/laguna-xs-2.1 | UNKNOWN | integrated-blocker-receipt | authorized NIM serving probe + served-model attestation for this model (no firing in this lane); listing/consumer refs verified offline, listing != serving |
| C5-R103 | LUC-NIM-1000-0152 | Nvidia NIM chat nvidia/nemotron-3-nano-omni-30b-a3b-reasoning | PROVEN | integrated | serving evidence: quarantine TRACE usable nano-omni completions; residual: model absent from worker.js listing (matrix+register only) |
| C5-R104 | LUC-NIM-1000-0153 | Nvidia NIM chat nvidia/nemotron-3.5-super-vl-120b-a12b | PROVEN | integrated | serving evidence: quarantine CALIBRATE+TRACE usable super-vl-120b completions |
| C5-R105 | LUC-NIM-1000-0154 | Nvidia NIM chat google/gemma-4-31b-it | UNKNOWN | integrated-blocker-receipt | authorized NIM serving probe + served-model attestation for this model (no firing in this lane); listing/consumer refs verified offline, listing != serving |
| C5-R106 | LUC-NIM-1000-0155 | Nvidia NIM chat meta/muse-glimmer-30b | UNKNOWN | integrated-blocker-receipt | authorized NIM serving probe + served-model attestation for this model (no firing in this lane); listing/consumer refs verified offline, listing != serving |
| C5-R107 | LUC-NIM-1000-0156 | Nvidia NIM chat z-ai/glm-5.3-flash | PROVEN | integrated | serving evidence: quarantine CALIBRATE usable glm-5.3-flash completions |
| C5-R108 | LUC-NIM-1000-0157 | ATLAS v1 agent RETIRED | PROVEN | integrated-blocker-receipt | RETIRED v1 agent in little-people/v1-rejected; exact prerequisite to reopen = Zack un-retire decision |
| C5-R109 | LUC-NIM-1000-0158 | BEACON v1 agent RETIRED | PROVEN | integrated-blocker-receipt | RETIRED v1 agent in little-people/v1-rejected; exact prerequisite to reopen = Zack un-retire decision |
| C5-R110 | LUC-NIM-1000-0159 | CINDER v1 agent RETIRED | PROVEN | integrated-blocker-receipt | RETIRED v1 agent in little-people/v1-rejected; exact prerequisite to reopen = Zack un-retire decision |
| C5-R112 | LUC-NIM-1000-0161 | FABLE v1 agent RETIRED | PROVEN | integrated-blocker-receipt | RETIRED v1 agent in little-people/v1-rejected; exact prerequisite to reopen = Zack un-retire decision |
| C5-R114 | LUC-NIM-1000-0163 | GATE gateway agent v2 | DISPROVEN | integrated | model CUSTODY_BLOCKED was excerpt-bound; GATE v2 source in little-people/v2/gate, live deploy not probed |
| C5-R124 | LUC-NIM-1000-0173 | pt-ledger append-only hash-linked signed ledger | PROVEN | integrated-blocker-receipt | git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN) |
| C5-R125 | LUC-NIM-1000-0174 | pt-absurd durable DAG executor (Snowball queue) | DISPROVEN | integrated-blocker-receipt | git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN) |
| C5-R126 | LUC-NIM-1000-0175 | pt-oracle evidence gating (candidate to proven) | PROVEN | integrated-blocker-receipt | git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN) |
| C5-R127 | LUC-NIM-1000-0176 | pt-percyphon deterministic identity engine | PROVEN | integrated-blocker-receipt | git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN) |
| C5-R128 | LUC-NIM-1000-0177 | pt-decent DeCENT JNI crypto core | PROVEN | integrated-blocker-receipt | git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN) |
| C5-R129 | LUC-NIM-1000-0178 | pt-coin CLSAG ring-signature coin | PROVEN | integrated-blocker-receipt | git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN) |
| C5-R130 | LUC-NIM-1000-0179 | pt-semantic SemanticBox encoder/decoder + oracle gate | PROVEN | integrated-blocker-receipt | git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN) |
| C5-R131 | LUC-NIM-1000-0180 | pt-ghost agent (JA3, mail_tm, impersonate, credentials) | PROVEN | integrated-blocker-receipt | git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN) |
| C5-R132 | LUC-NIM-1000-0181 | pt-mcp MCP tool registry + canvas + sessions | PROVEN | integrated-blocker-receipt | git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN) |
| C5-R133 | LUC-NIM-1000-0182 | pt-council verdict machinery | PROVEN | integrated-blocker-receipt | git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN) |
| C5-R134 | LUC-NIM-1000-0183 | pt-db database layer (SurrealDB + redb + memmap2) | PROVEN | integrated-blocker-receipt | git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN) |
| C5-R135 | LUC-NIM-1000-0184 | pt-reticulum minimal RNS client | PROVEN | integrated-blocker-receipt | git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN) |
| C5-R136 | LUC-NIM-1000-0185 | pt-truecrypto (12 sub-crates, 2nd-largest crate dir) | PROVEN | integrated-blocker-receipt | git custody landing of recovered pt source + per-row acceptance suite + wired consumer (source present non-git, acceptance UNKNOWN) |
| C5-R137 | LUC-NIM-1000-0186 | cl0wnCar69_p1nkSoC Android on-device LLM app | UNKNOWN | integrated-blocker-receipt | recover/hash-pin cl0wnCar69 canonical snapshot + model licence/hash (no local source in bounded search) |
| C5-R138 | LUC-NIM-1000-0187 | PALANTOUR scaffold crates (named as if built) | DISPROVEN | integrated-blocker-receipt | git custody + per-crate coverage table vs current graph/memory contracts (scaffolds recovered, hypergraph manifest-only UNKNOWN) |
| C5-R139 | LUC-NIM-1000-0188 | Exchange key: NVIDIA NIM | UNKNOWN | integrated-blocker-receipt | authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving |
| C5-R140 | LUC-NIM-1000-0189 | Exchange key: DeepSeek | UNKNOWN | integrated-blocker-receipt | authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving |
| C5-R141 | LUC-NIM-1000-0190 | Exchange key: Groq | UNKNOWN | integrated-blocker-receipt | authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving |
| C5-R142 | LUC-NIM-1000-0191 | Exchange key: Cerebras | UNKNOWN | integrated-blocker-receipt | authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving |
| C5-R143 | LUC-NIM-1000-0192 | Exchange key: Mistral | UNKNOWN | integrated-blocker-receipt | authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving |
| C5-R144 | LUC-NIM-1000-0193 | Exchange key: Cohere | UNKNOWN | integrated-blocker-receipt | authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving |
| C5-R145 | LUC-NIM-1000-0194 | Exchange key: OpenRouter | UNKNOWN | integrated-blocker-receipt | authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving |
| C5-R146 | LUC-NIM-1000-0195 | Exchange key: ai-router (failover pool) | UNKNOWN | integrated-blocker-receipt | authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving |
| C5-R147 | LUC-NIM-1000-0196 | Exchange key: Cloudflare Workers AI (via lucidota-ai proxy) | UNKNOWN | integrated-blocker-receipt | authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving |
| C5-R148 | LUC-NIM-1000-0197 | Exchange key: Friendli | UNKNOWN | integrated-blocker-receipt | authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving |
| C5-R149 | LUC-NIM-1000-0198 | Exchange key: Zen / OpenCode | UNKNOWN | integrated-blocker-receipt | authorized live serving/credential probe (firing lane/Zack spend grant if paid) + broker/quota binding; matrix+register refs verified, listing != serving |
| C5-R150 | LUC-NIM-1000-0199 | Nvidia NIM chat openai/gpt-oss-20b (DEAD 2026-11-21) | PROVEN | integrated-blocker-receipt | RETIRE tombstone gpt-oss-20b EOL in worker.js; prerequisite to reopen: newer verified evidence + Zack-approved lifecycle transition |
| C5-R151 | LUC-NIM-1000-0200 | Exchange proven: NIM google/gemma-4-31b-it (inference) | UNKNOWN | integrated-blocker-receipt | authorized serving probe + served-model attestation (no firing in this lane); exact model in matrix+register verified, listing != serving |
| C5-R152 | LUC-NIM-1000-0201 | Exchange proven: Groq qwen/qwen3.8-27b (inference) | UNKNOWN | integrated-blocker-receipt | authorized serving probe + served-model attestation (no firing in this lane); exact model in matrix+register verified, listing != serving |
| C5-R153 | LUC-NIM-1000-0202 | Exchange proven: Cerebras qwen-3.8-27b (inference) | UNKNOWN | integrated-blocker-receipt | authorized serving probe + served-model attestation (no firing in this lane); exact model in matrix+register verified, listing != serving |
| C5-R154 | LUC-NIM-1000-0203 | Exchange proven: Mistral ministral-14b-latest (inference) | UNKNOWN | integrated-blocker-receipt | authorized serving probe + served-model attestation (no firing in this lane); exact model in matrix+register verified, listing != serving |
| C5-R155 | LUC-NIM-1000-0204 | Exchange proven: Cohere command-r7b-12-2024 (inference) | UNKNOWN | integrated-blocker-receipt | authorized serving probe + served-model attestation (no firing in this lane); exact model in matrix+register verified, listing != serving |
| C5-R156 | LUC-NIM-1000-0205 | Exchange proven: Cloudflare @cf/google/gemma-4-26b-a4b-it (inference) | UNKNOWN | integrated-blocker-receipt | authorized serving probe + served-model attestation (no firing in this lane); exact model in matrix+register verified, listing != serving |
| C5-R157 | LUC-NIM-1000-0206 | Exchange proven: NIM nvidia/nemotron-3-embed-1b (embedding, 2048 dims) | UNKNOWN | integrated-blocker-receipt | authorized serving probe + served-model attestation (no firing in this lane); exact model in matrix+register verified, listing != serving |
| C5-R158 | LUC-NIM-1000-0207 | Exchange proven: Cloudflare @cf/baai/bge-base-en-v1.5 (embedding, 768 dims) | UNKNOWN | integrated-blocker-receipt | authorized serving probe + served-model attestation (no firing in this lane); exact model in matrix+register verified, listing != serving |
| C5-R159 | LUC-NIM-1000-0208 | Exchange proven: ai-router failover pool (unpinned inference only) | UNKNOWN | integrated-blocker-receipt | authorized serving probe + served-model attestation (no firing in this lane); exact model in matrix+register verified, listing != serving |
| C5-R160 | LUC-NIM-1000-0209 | Exchange proven: OpenRouter baidu/ernie-5.5-flash-preview:free (inference) | UNKNOWN | integrated-blocker-receipt | authorized serving probe + served-model attestation (no firing in this lane); matrix+register verified; content registry_id mismatches calls.csv (pinned) |
| C5-R161 | LUC-NIM-1000-0210 | Indy polycareer treelite routing gate (candidate organelle) | UNKNOWN | integrated-blocker-receipt | recover donor model/schema/manifest + provenance, then bind existing policy/selection contracts (no bound local source, bounded search) |
| C5-R162 | LUC-NIM-1000-0211 | Indy polycareer role-router (candidate organelle) | UNKNOWN | integrated-blocker-receipt | recover donor model/schema/manifest + provenance, then bind existing policy/selection contracts (no bound local source, bounded search) |
| C5-R164 | LUC-NIM-1000-0213 | Landlock self-restriction fixture harness (WO-031) | PROVEN | integrated |  |
| C5-R165 | LUC-NIM-1000-0214 | seccomp self-test filter binary (filtertest) | PROVEN | integrated |  |
| C5-R166 | LUC-NIM-1000-0215 | Property-based invariant tests (pouw-mesh) | PROVEN | integrated-blocker-receipt | git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN) |
| C5-R167 | LUC-NIM-1000-0216 | Dev-graph enrichment + master graph builder (enrich-graphs-rs) | PROVEN | integrated |  |
| C5-R168 | LUC-NIM-1000-0217 | Indirect prompt-injection scanner (Subcanopy Guard) — FOREIGN, AGPL-3.0 | PROVEN | integrated-blocker-receipt | Zack licence/adoption decision for foreign vendored AGPL-3.0 subcanopy-guard; do not vendor-merge |
| C5-R169 | LUC-NIM-1000-0218 | Panopticon defect-graph ingest (round12-append) | PROVEN | integrated-blocker-receipt | git custody landing of non-git owner source + per-row acceptance suite + wired consumer (source present, acceptance UNKNOWN) |
| C5-R170 | LUC-NIM-1000-0219 | ready_queue | PROVEN | integrated-blocker-receipt | Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA) + git custody landing |
| C5-R171 | LUC-NIM-1000-0220 | workflow_spec_v2_typed_port_graph_validation | PROVEN | integrated-blocker-receipt | Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA) + git custody landing |
| C5-R172 | LUC-NIM-1000-0221 | workflow_spec_v1_and_v1_to_v2_conversion | UNKNOWN | integrated-blocker-receipt | recover 7 workflow fixture originals (migration tests 1/3, 2 NotFound) + Louisiana merge-target/git custody decision |
| C5-R173 | LUC-NIM-1000-0222 | ontology_compilation_go50_d25_c25 | UNKNOWN | integrated-blocker-receipt | operator gate ontology: ontology.rs labels client ring C-25 vs ratified C-25=Cypher/CO-25=client; Zack decision required + non-git recovered custody |
| C5-R174 | LUC-NIM-1000-0223 | provenance_graph | PROVEN | integrated-blocker-receipt | Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA) + git custody landing |
| C5-R175 | LUC-NIM-1000-0224 | system1_engine_intake_routing | PROVEN | integrated-blocker-receipt | Zack merge-target decision for recovered Louisiana tree (standalone vs organelles vs OPERATION-LOUISIANA) + git custody landing |
| C5-R178 | LUC-NIM-1000-0227 | runtime_memory_adapters_and_evidence_deref | UNKNOWN | integrated-blocker-receipt | Zack merge-target decision for recovered Louisiana tree + git custody landing; model returned no claims (CUSTODY_BLOCKED, excerpt-bound); evidence_deref.rs absent from recovered luci2ota-runtime (memory_adapters present) |
| C5-R179 | LUC-NIM-1000-0228 | empirical_intent_observation_store | PROVEN | integrated | residual UNKNOWN: wired consumer beyond recovered source + C1 cargo 12 passed |
| C5-R181 | LUC-NIM-1000-0229 | router_core_decision_engine | UNKNOWN | integrated-blocker-receipt | recover + hash-pin canonical owner source tree (top-level absent bounded; recovered copies identity unadjudicated) + Louisiana merge decision |
| C5-R182 | LUC-NIM-1000-0230 | capability_index_retrieval | UNKNOWN | integrated-blocker-receipt | recover + hash-pin canonical owner source tree (top-level absent bounded; recovered copies identity unadjudicated) + Louisiana merge decision |
| C5-R184 | LUC-NIM-1000-0232 | babel_metamorphic_verification_gate | DISPROVEN | integrated | model CUSTODY_BLOCKED excerpt-bound; full babel source present; residual acceptance suite/wired consumer UNKNOWN |
| C5-R185 | LUC-NIM-1000-0233 | graphapp_adaptive_runtime_and_actor_engine | PROVEN | integrated | residual UNKNOWN: acceptance suite + wired consumer beyond recovered source |
| C5-R187 | LUC-NIM-1000-0235 | graphapp_merge_and_permission_grants | PROVEN | integrated | residual UNKNOWN: acceptance suite + wired consumer beyond recovered source |
| C5-R188 | LUC-NIM-1000-0236 | lowland_boundary_enforcement | DISPROVEN | integrated | model CUSTODY_BLOCKED excerpt-bound; full lowland source present; residual acceptance/wired consumer UNKNOWN |

Denominators after ledger update (expected): C5 integrated 105+94=199/296;
overall integrated 522+94=616/2000. Validator output is authority.
