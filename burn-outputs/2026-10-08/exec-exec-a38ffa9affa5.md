# Burn execution exec-a38ffa9affa5

- ts: 2026-10-08T20:41:03Z
- lane: nvidia
- task_id: task-82a7d815f44b
- kind: audit_rs (round 6)
- objective: audit indy-reads voice.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7cfe1fc2b03a2a4b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18142
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a38ffa9affa5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a38ffa9affa5.txt

## Output excerpt

**INTERNAL REASONING (≈120 tokens)**  
Scanned the file for public items, evidence‑related fields, panic‑inducing macros, and high‑impact design gaps. Noted missing Tone::base implementation, lack of evidence tracking in VoiceProvenance, and reliance on static strings.

---

### 1. PUBLIC API TABLE  

| Item | Kind | Contract (inputs → outputs, invariants) |
|------|------|------------------------------------------|
| `VoiceState` | `pub struct` | Holds deterministic prosody fields (`rate`, `pitch`, `pause_ms`, `emphasis`, `breath`, `voice_id`, `emotion`). All fields are immutable after construction; `rate` ∈ [0.5,2.0], `pitch` ∈ [0.0,2.0], `pause_ms` ≥ 0. |
| `Emphasis` | `pub enum` | Discriminates where prosodic weight falls: `Claim`, `EvidenceGap`, `Verdict`, `Neutral`. No data; exhaustive. |
| `VoiceProvenance` | `pub struct` | Records utterance provenance: `speaker`, `agent`, `persona`, `voice_id`, `graph_revision`, `epistemic_state`, `provenance`, `generated_at_ms`. All fields are `&'static str` except `persona:String` and `u64` timestamp. |
| `ScullyEra` | `pub enum` | Era‑based voice modifiers (`Rookie`, `Prime`, `Veteran`). Provides `parse_label(&str) -> Self` (case‑insensitive, maps unknown → `Prime`) and `base() -> (f32,f32,u64,bool,&'static str)` (rate, pitch, pause_ms, breath, suffix). |
| `Tone` | `pub enum` | Delivery color overlay (`Dry`, `Clinical`, `Warm`, `Steel`). Provides `parse_label(&str) -> Self` (case‑insensitive, unknown → `Dry`). Intended `base() -> (f32,f32,u64)` multiplier/addend (currently incomplete). |

*Note:* `composed_voice_id`, `voice_id_for_persona`, `ScullyEra::base`, and `Tone::base` are **not** `pub` and thus omitted from the public API.

---

### 2. EVIDENCE VIOLATIONS  

| Location | Issue | Line |
|----------|-------|------|
| `VoiceProvenance` struct | No field to capture evidence path; setting `epistemic_state` to a `PROVEN`/`verified` variant would record a claim as proven without an evidential trail. | 38‑48 (struct definition) |
| (Potential) Any constructor or setter that assigns `VoiceProvenance::epistemic_state = EpistemicStatus::Proven` without also populating an evidence field would violate the “no proven claim without evidence” rule. | — (no such code visible, but the struct enables the violation) |

---

### 3. PANIC SURFACES  

No `unwrap`, `expect`, `panic!`, or `unreachable!` found outside `#[cfg(test)]`. Hence **no panic surfaces** in the provided excerpt.

---

### 4. TOP 3 RISKS  

| Rank | Risk | Why it’s consequential | Concrete remediation |
|------|------|------------------------|----------------------|
| 1 | **Missing evidence tracking** – `VoiceProvenance` can record a proposition as `PROVEN` without any evidence reference, undermining the ledger’s trust model. | Add an `evidence: &'static str` (or `Option<&'static str>`) field to `VoiceProvenance` and require it when `epistemic_state` indicates a verified status. Update all constructors/setters to enforce the invariant (e.g., via
