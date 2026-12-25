# NIM-296 C1 rows 126-165 — adjudication receipt (2026-12-24, NO NIM fired)

40 lowest fired-unadjudicated slots (ledger rechecked: 107 total).
Seed permutation DISPROVEN: `seed_nim296_c1.py` seeded prompt Pnnn into
C1-Rnnn; titles are permuted (row126=P165, row127=P051, row156=P126,
row164=P137, row165=P293, …). Adjudication used TRUE row output
(title `Row N`) vs local source. Canonical round2 C1 remains firing
lane's; no firing here. NIM text outputs that invent implementations /
receipt hashes were NOT adopted; adjudication UNKNOWN where acceptance
is unproven.

Probe: `probe_c1_rows126_165.py` offline, mutation controls included
(result in ledger test_result). No secrets read.

## Per row
- 126-136 pt-oracle/percyphon/decent/coin/semantic/ghost/mcp/council/
  db/reticulum/truecrypto: integrated-blocker-receipt. Span-recovered
  source present in `pt-crypto-dive/resurrected/span-recovered/`
  (file counts in probe; pt-truecrypto 51 files, pt-coin 14), so
  source-absence is DISPROVEN locally — but tree is non-git custody,
  acceptance tests/wiring into a real consumer unproven, original
  archive relation UNKNOWN. Prerequisite: git custody landing +
  per-row acceptance suite + wired consumer.
- 137 cl0wnCar69_p1nkSoC Android: integrated-blocker-receipt. No span
  crate, no top-level dir (bounded). Prerequisite: recover/hash-pin
  canonical project snapshot + model license/hash.
- 138 palantour scaffolds: integrated-blocker-receipt. Six scaffold
  crates span-recovered (hindsight/mindcache/minicache/bitemporal/
  cognee/memento); lucidota-hypergraph manifest-only UNKNOWN.
  Prerequisite: git custody + per-crate coverage table vs current
  graph/memory contracts; do not fabricate seven systems.
- 139-149 exchange keys (NIM/DeepSeek/Groq/Cerebras/Mistral/Cohere/
  OpenRouter/ai-router/Cloudflare/Friendli/Zen): integrated-blocker-
  receipt. Provider present in `exchange/docs/provider-matrix-w5.csv`
  + `exchange/register-batch.jsonl` (probe, mutation-controlled);
  listing != serving, credential validity, or spend authority.
  Prerequisite: authorized live serving/credential probe per provider
  (firing lane / Zack spend grant where paid) + broker/quota binding.
- 150 NIM openai/gpt-oss-20b tombstone: integrated-blocker-receipt
  (retire). `exchange/worker.js` comment: EOL, absent from /v1/models,
  0% serving — non-selection evidenced offline; live catalog not
  probed. Prerequisite to reopen: newer verified evidence record +
  Zack-approved lifecycle transition.
- 151-160 exchange proven models (gemma-4-31b, Groq/Cerebras qwen3.8,
  ministral-14b, command-r7b, Cloudflare gemma-4-26b, nemotron-embed
  2048d, bge-base 768d, ai-router pool, ernie-5.5-flash:free):
  integrated-blocker-receipt. Exact model string in matrix+register
  (151 also worker.js consumer ref); historical TEST-VERIFIED is not
  a current serving measurement. Prerequisite: authorized serving
  probe + served-model attestation per model (firing lane owns).
- 161 indy-polycareer-treelite / 162 role-router / 163 soleita:
  integrated-blocker-receipt. No polycareer/role-router/soleita
  top-level source (bounded); fraud-treelite + treelite-research exist
  with no polycareer binding evidenced. Prerequisite: recover donor
  model/schema/manifest + provenance, then bind to existing
  policy/selection contracts — candidate score is not a grant.
- 164 Landlock wo031-fixture: integrated. Source
  `full-send/wo-200/wo031-fixture/src/main.rs` + trace.txt HARNESS
  VERDICT PASS, source-manifest sha256 49287826… pinned in trace;
  `cargo test --offline -j1` 1 passed (RAM available >800MB checked).
  Non-git owner; receipt commit in compute carries custody.
- 165 filtertest seccomp: integrated. Source `filtertest/src/main.rs`
  sha256 6462d821…; `cargo run --offline -j1` exit 0,
  "write after filter: OK" (RAM >800MB checked). Non-git owner;
  receipt commit in compute carries custody.
