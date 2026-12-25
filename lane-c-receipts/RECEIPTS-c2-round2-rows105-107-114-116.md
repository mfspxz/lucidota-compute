# C2 round2 rows 105/106/107/114/115/116 — integration receipt (2026-12-25, NO NIM fired)

Slots: C2-R105 (round2:323), C2-R106 (325), C2-R107 (327),
C2-R114 (329), C2-R115 (331), C2-R116 (333). Ledger recheck: all six
were stale `queued-existing` despite usable results in
`round2-prompt-pack/quarantine/results.jsonl`.
Probe: `probe_c2_round2_rows105_107_114_116.py` **60/60 PASS** (offline).

Binding (all 6): exactly one prompt + one result per id; prompt sha256
recomputed == prompt field == result `prompt_sha256`; status ok,
finish stop, usable, served `qwen/qwen4-35b-a3b`, 6/6 sections,
model verdict UNKNOWN (not promoted); mutated-prompt comparator fails.

## Rows 105/106/107 — integrated-blocker-receipt, adjudication UNKNOWN
- 105 `google/gemma-4-31b-it`, 107 `z-ai/glm-5.3-flash`: in
  provider-matrix-w5.csv + register-batch nim-nvidia + 1 consumer ref
  each in exchange/worker.js (sha256 4bcb7c0e…ca3b). Slug-existence
  doubt in the 105 answer is DISPROVEN at listing layer; listing is
  not capacity.
- 106 `meta/muse-glimmer-30b`: matrix + register nim-nvidia, absent
  from worker.js (no hardcode consumer), also registered
  openrouter/paid (substitution/spend surface).
- Pin machinery present in worker.js: model_exact, failover-pool
  pinned refusal, MODEL_MISMATCH / no-silent-substitution,
  spend_authority gate. Mutated model ids absent (controls pass).
- BLOCKER (exact prerequisite, all 3): current serving probe +
  served-model attestation require an authorized NIM call per model;
  this lane is forbidden to fire. TEST-VERIFIED ladder stays
  unproven-current until the firing lane runs it.

## Rows 114/115/116 — integrated, adjudication DISPROVEN
Model UNKNOWN / no-local-source linkage is DISPROVEN: source is in
little-people/v2 (non-git tree, hash-pinned by probe).
- 114 GATE `v2/gate/worker.js` (189 lines, sha256 336e7d66…):
  node --check ok; 3 keyed routes fail-closed (unconfigured→503,
  bad key→401). Destination cloudflare matches STACK host claim.
- 115 KEEPER `v2/keeper/src/main.rs` (681 lines, sha256 e5d2a334…):
  loopback bind, empty-key fail-closed exit, secret guard in source.
  No cargo build run in this lane (source-anchor only).
- 116 SCOUT `v2/scout/scout/scout.py` (114 lines, sha256 96c6765e…):
  compiles in-memory; workflow file present; GATE health target in
  source. EXTERNAL-NO-LOCAL-SOURCE linkage DISPROVEN.
- Residual UNKNOWN (all 3): live deploy state not probed (no external
  calls); per-row acceptance suite beyond source/syntax/auth anchors
  not run. Recorded in ledger blocker column, not hidden.
