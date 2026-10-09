# Burn execution exec-70cc16b4c3a1

- ts: 2026-10-08T20:28:13Z
- lane: nvidia
- task_id: task-18861e577bbc
- kind: audit_rs (round 2)
- objective: audit indy-reads voice.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f4e531417e9e0119
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23917
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-70cc16b4c3a1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-70cc16b4c3a1.txt

## Output excerpt

**1. PUBLIC API TABLE**

| Item | Kind | Contract (inputs → outputs, invariants) |
|------|------|------------------------------------------|
| `VoiceState` | `pub struct` | Holds deterministic prosody for one utterance: `rate (0.5‑2.0)`, `pitch (0.0‑2.0)`, `pause_ms`, `emphasis`, `breath`, `voice_id: &'static str`, `emotion`. All fields are immutable after construction. |
| `Emphasis` | `pub enum` | Discriminates where linguistic weight falls: `Claim`, `EvidenceGap`, `Verdict`, `Neutral`. No data; `Copy`, `Eq`, `Hash`. |
| `VoiceProvenance` | `pub struct` | Records utterance provenance: `speaker`, `agent`, `persona`, `voice_id`, `graph_revision`, `epistemic_state`, `provenance: &'static str`, `generated_at_ms`. All fields are read‑only after creation. |
| `ScullyEra` | `pub enum` | Models three era‑based voice styles (`Rookie`, `Prime` `[default]`, `Veteran`). Provides `parse_label(&str) -> Self` and `base() -> (f32, f32, u64, bool, &'static str)` (rate, pitch, pause_ms, breath, suffix). |
| `Tone` | `pub enum` | Models delivery colour (`Dry` `[default]`, `Clinical`, `Warm`, `Steel`). Provides `parse_label(&str) -> Self`. (The file is truncated; the intended `(rate_mul, pitch_mul, pause_add_ms)` method is missing.) |
| `composed_voice_id` | `pub fn` | `fn composed_voice_id(persona: &str, suffix: &str) -> &'static str` → returns a pre‑allocated static voice‑id string built from the persona’s base id and era suffix; panics‑free, uses exhaustive match with a safe fallback. |
| `voice_id_for_persona` | `pub fn` | `fn voice_id_for_persona(persona: &str) -> &'static str` → maps known personas (`lucidota`, `archivist`, `wreck`, `captain`) to their static ids (`V-013`, `V-021`, `V-034`, `V-042`); any unknown input yields the default Indy id `V-007`. |
| `ScullyEra::parse_label` | `pub fn` | `fn parse_label(s: &str) -> ScullyEra` → case‑insensitive mapping from label strings (`rookie`, `young`, `1993` → `Rookie`; `veteran`, `older`, `old`, `2024` → `Veteran`; else `Prime`). |
| `ScullyEra::base` | `pub fn` | `fn base(self) -> (f32, f32, u64, bool, &'static str)` → returns era‑specific multipliers and suffix: Rookie `(1.08,1.12,120,true,"R")`; Prime `(1.00,1.00,250,false,"P")`; Veteran `(0.90,0.86,400,true,"V")`. |
| `Tone::parse_label` | `pub fn` | `fn parse_label(s: &str) -> Tone` → case‑insensitive mapping from label strings (`clinical` → `Clinical`, `warm` → `Warm`, `steel` → `Steel`; else `Dry`). |
| *(missing)* `Tone::…` | `pub fn` | *(The file ends before the method that should return `(rate_mul, pitch_mul, pause_add_ms)` is defined.)* |

---

**2. EVIDENCE VIOLATIONS**

*No explicit evidence‑recording logic appears in the supplied fragment.*  
The only place where a claim could be marked as **PROVEN** without an accompanying evidence path is the `epistemic_state: EpistemicStatus` field inside `VoiceProvenance`. If code elsewhere sets `epistemic_state = EpistemicStatus::Proven` without checking that an evidence trail exists, the violation would occ
