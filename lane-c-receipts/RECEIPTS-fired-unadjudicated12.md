# Fired-unadjudicated 12 — permutation-corrected adjudication (2026-12-24, no NIM fired)

Seed defect: `seed_nim296_c1.py` seeded nim-296 **P\<n\>** text into ledger
**C1-R\<n\>**, but P-number is a permutation index, not the row. The prompt
title carries the true row. Each text below is adjudicated against its
**true Row N** source/owner, never the seeded row's owner. Clearing a
mis-seeded slot does **not** adjudicate that seeded row's canonical round2
C1 job — that job remains the firing lane's (source_job in ledger).

All 12 outputs are text-only (`closure=NOT_CLOSED_TEXT_ONLY`, sha256 pinned
in `nim296-seed-c1.jsonl`): skeletons/plans with omitted/UNKNOWN/not-provided
markers. Their "integrated implementation" claim is DISPROVEN as code in
every case; nothing from the texts was merged. True-row state rests on the
probe (`probe_fired_unadjudicated12.py`, offline, mutation controls) plus
prior lane integration of the true row, cited per line.

| Seeded slot | P → true Row | Adjudication | Disposition | True-row evidence / exact prerequisite |
|---|---|---|---|---|
| C1-R183 | P183 → Row 169 Panopticon defect-graph ingest | UNKNOWN | integrated-blocker-receipt | Source present (`panopticon/round12-append.py` DEFS + nodes/edges.jsonl); P183 Rust port omitted DEFS, not merged. Prerequisite: git custody landing of non-git owner source + per-row acceptance suite + wired consumer (as C1-R169, commit 7348bd5). |
| C1-R189 | P189 → Row 53 Fabric adapters | DISPROVEN | integrated | `dispatch-fabric/crates/fabric-adapters/src/{lib,copilot}.rs` present; adapters unwired outside tests (C1/C2-R053 DISPROVEN, d33fea4). P189 invented NormalizedResponse wiring, not merged. Residual: no non-test consumer. |
| C1-R191 | P191 → Row 179 empirical_intent_observation_store | UNKNOWN | integrated | Crate absent at `organelles/crates/router-empirical` (bounded); true row integrated via recovered tree, 12 tests (C1/C2-R179, 9405fe7, `organelles/docs/nim296-laneA-remaining.md`). P191 sqlite/Arc-Mutex design omitted bodies, not merged. |
| C1-R194 | P194 → Row 232 War-room prompt packer | UNKNOWN | integrated | `compute/warroom.py` `pack()` + EVIDENCE INDEX/SELF-AUDIT/NEXT_ACTIONS present; C1-R232 PROVEN (56bf0f2). P194 Rust port not merged (Python canonical stands). |
| C1-R195 | P195 → Row 233 Provider adapters | DISPROVEN | integrated | `compute/adapters/{nvidia,gemini}.py` present; no non-test register consumer (C1-R233 DISPROVEN seeded). P195 admitted it cannot execute/access files; plan only. |
| C1-R196 | P196 → Row 234 Token-bucket rate limiters | DISPROVEN | integrated | `compute/nvidia_rpm.py` DEFAULT_RPM=39 strict rolling + `adapters/gemini_rpm.py` DEFAULT_RPM=10 already; P196 claim "token bucket, not strict rolling-window" DISPROVEN vs source. C1/C2-R234 PROVEN (56bf0f2). |
| C1-R197 | P197 → Row 27 Template engine | UNKNOWN | integrated | `organelles/crates/ref-template-engine` + `tests/nim296_c1_row27.rs` present; C1-R027 integrated UNKNOWN (796b352). P197 placeholder diff not merged. |
| C1-R198 | P198 → Row 90 NIM chat other model IDs | UNKNOWN | integrated-blocker-receipt | Model refs in `compute/registry.json` (listing ≠ serving). Prerequisite: authorized live serving probe (firing lane; this lane no firing) — as C1-R090 (5be91da). P198 placeholder only. |
| C1-R199 | P199 → Row 99 NIM nemotron-3-ultra-550b-a55b | UNKNOWN | integrated-blocker-receipt | Exact model id in registry; serving UNKNOWN. Prerequisite: authorized live serving probe — as C1-R099 (5be91da). |
| C1-R200 | P200 → Row 100 NIM nemotron-3.5-lightning-30b-a3b | UNKNOWN | integrated-blocker-receipt | Model ref in registry; serving UNKNOWN. Prerequisite: authorized live serving probe — as C1-R100 (5be91da). |
| C1-R217 | P217 → Row 162 Indy polycareer role-router | UNKNOWN | integrated-blocker-receipt | Prompt contract IN/OUT UNKNOWN, no bound paths (bounded). Prerequisite: recover donor model/schema/manifest + provenance, then bind policy/selection contracts — as C1-R162 (d4ad6cd). P217 skeleton only. |
| C1-R277 | P277 → Row 121 Wreck change governor | UNKNOWN | integrated | `wreck/` present; C1-R121 integrated UNKNOWN, probe 42/42 (45f10f2). P277 skeleton tests/invented repo URLs not merged/promoted. |

Denominators before: integrated 405/2000, fired-unadjudicated 12.
This batch: 7 integrated + 5 integrated-blocker-receipt = 12 slots cleared;
canonical round2 C1 jobs for seeded rows 183,189,191,194,195,196,197,198,
199,200,217,277 remain firing-lane work, not adjudicated here.
