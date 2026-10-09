# Burn execution exec-18ec584cccdd

- ts: 2026-10-08T20:47:35Z
- lane: nvidia
- task_id: task-d6f571aadfc7
- kind: audit_rs (round 8)
- objective: audit indy-reads voice.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: da78de2b31fa43c8
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22830
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-18ec584cccdd"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-18ec584cccdd.txt

## Output excerpt

**Internal reasoning (under 300 tokens)**  
The file defines voice‑related data structures and helpers. Public API consists of the exported structs/enums. No explicit panics appear. Potential issues: (1) VoiceState fields lack range validation; (2) VoiceProvenance.epistemic_state can be set to PROVEN without evidence; (3) composed_voice_id’s fallback may mask missing persona/suffix combos. Each can be caught with simple deterministic unit tests.

---

### 1. PUBLIC API TABLE  

| Item | Kind | Contract (inputs → outputs, invariants) |
|------|------|------------------------------------------|
| `VoiceState` | struct | Holds prosody fields: `rate` (0.5‑2.0), `pitch` (0.0‑2.0), `pause_ms` (≥0), `emphasis` (`Emphasis`), `breath` (bool), `voice_id` (`&'static str`), `emotion` (`Emotion`). No runtime validation. |
| `Emphasis` | enum | Variants: `Claim`, `EvidenceGap`, `Verdict`, `Neutral`. Represents which part of an utterance is stressed. |
| `VoiceProvenance` | struct | Metadata for an utterance: `speaker` (`&'static str`), `agent` (`&'static str`), `persona` (`String`), `voice_id` (`&'static str`), `graph_revision` (`String`), `epistemic_state` (`EpistemicStatus`), `provenance` (`&'static str`), `generated_at_ms` (`u64`). Intended to be immutable after creation. |
| `ScullyEra` | enum | Variants: `Rookie`, `Prime` (default), `Veteran`. Encodes era‑based prosody adjustments. |
| `ScullyEra::parse_label` | fn (private) | `&str → ScullyEra`. Accepts case‑insensitive labels: “rookie”/“young”/“1993” → `Rookie`; “veteran”/“older”/“old”/“2024” → `Veteran`; else `Prime`. |
| `ScullyEra::base` | fn (private) | `ScullyEra → (f32, f32, u64, bool, &'static str)`. Returns era‑specific base values: rate multiplier, pitch multiplier, pause ms, breath flag, voice‑suffix. |
| `Tone` | enum | Variants: `Dry` (default), `Clinical`, `Warm`, `Steel`. Modifies prosody on top of era. |
| `Tone::parse_label` | fn (private) | `&str → Tone`. Accepts case‑insensitive: “clinical” → `Clinical`, “warm” → `Warm`, “steel” → `Steel`; else `Dry`. |

---

### 2. EVIDENCE VIOLATIONS  

| Location (line) | Description |
|-----------------|-------------|
| `VoiceProvenance` struct (lines ~30‑38) | The field `epistemic_state: EpistemicStatus` can be set to a value representing **PROVEN**/verified without any accompanying evidence path being recorded or checked. The struct itself does not enforce that a PROVEN state requires an evidence reference, allowing a claim to be marked as verified purely by provenance. |

*(No other evidential fields are present in this file.)*

---

### 3. PANIC SURFACES  

| Location (line) | Construct | Severity | Fix |
|-----------------|-----------|----------|-----|
| None | No `unwrap`, `expect`, `panic!`, or `unreachable!` outside `#[cfg(test)]` found. | – | – |

---

### 4. TOP 3 RISKS  

| Rank | Risk | Concrete Remediation |
|------|------|----------------------|
| **1** | **Unvalidated VoiceState ranges** – `rate`, `pitch`, `pause_ms` could be set out
