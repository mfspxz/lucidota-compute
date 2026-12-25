# Rows 103/104/106 — blocker receipt (2026-12-24, backlog lane; NO NIM fired)

Slots: C2-R103 (round2:319), C2-R104 (round2:321), C1-R106 (round2:324).
All three NIM verdicts UNKNOWN; adjudicated vs source by
`probe_rows103_104_106.py` 22/22 PASS (offline; worker.js sha256
4bcb7c0ecebf23757f679ad261905b53277a6abcd11f88d1cd74275d8c69ca3b).

PROVEN offline: all three models in provider-matrix-w5.csv + registered
nim-nvidia in register-batch.jsonl (live-/models 2026-11-21; listing is not
capacity). Row104 super-vl-120b-a12b is in worker.js ballot voter seed +
wave8 test (reachable consumer ref). Rows 103 nano-omni / 106 muse-glimmer
absent from worker.js — routable only via model_capabilities rows, no
hardcoded consumer. Pin machinery present: model_exact, failover-pool
pinned-model refusal, MODEL_MISMATCH/no-silent-substitution, unlisted-model
refusal, paid spend_authority gate (106 also registered openrouter/paid).
Stale evidence not promoted: 2026-10-07 reprobe muse-glimmer working
echo==pin; nano-omni 503 ResourceExhausted (capacity, not death).
Mutation controls: mutated ids absent from matrix+worker; pin swap distinct.

BLOCKER (exact prerequisite, all 3): current serving probe + sealed-corpus
qualification + served-model attestation require an authorized NIM call per
model; this lane is forbidden to fire (firing lane owns it, currently
429-stopped). Until then ladder TEST-VERIFIED stays unproven-current;
do not retire 103/106 (no-consumer-hardcode != dead model).
