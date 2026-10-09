# Burn execution exec-eaad435c7304

- ts: 2026-10-08T20:57:33Z
- lane: nvidia
- task_id: task-4bd955ae65d5
- kind: audit_rs (round 11)
- objective: audit indy-reads voice.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5560276ded041e73
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 32864
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-eaad435c7304"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-eaad435c7304.txt

## Output excerpt

**Internal reasoning (≈180 tokens)**  
- Scan file for pub items: structs VoiceState, Emphasis, VoiceProvenance, enums ScullyEra, Tone; functions composed_voice_id, voice_id_for_persona, ScullyEra::{parse_label,base}, Tone::parse_label.  
- Look for evidence violations: VoiceProvenance stores epistemic_state but lacks evidence field → could record PROVEN/verified without proof.  
- Panic surfaces: none found (no unwrap/expect/panic!/unreachable! outside tests).  
- Risks: 1) Missing evidence path; 2) composed_voice_id default hides missing match arms; 3) VoiceState fields lack range enforcement.  
- Remedies: add evidence field, replace match with exhaustive lookup, add validated constructor.  
- CI checks: unit test for evidence requirement, test all persona/suffix combos, test VoiceState constructor rejects out‑of‑range values.

---

### 1. PUBLIC API TABLE

| Item | Contract (inputs → outputs, invariants) |
|------|------------------------------------------|
| `pub struct VoiceState` | Holds prosody fields; **rate** ∈ [0.5,2.0], **pitch** ∈ [0.0,2.0], **pause_ms** ≥0, **emphasis** ∈ {Claim,EvidenceGap,Verdict,Neutral}, **breath** bool, **voice_id** &'static str, **emotion** Emotion. |
| `pub enum Emphasis` | Discriminant indicating which utterance part is stressed; no data. |
| `pub struct VoiceProvenance` | Records utterance metadata: **speaker**, **agent**, **persona**, **voice_id**, **graph_revision**, **epistemic_state**, **provenance** label, **generated_at_ms**; *no evidence field*. |
| `pub fn composed_voice_id(persona: &str, suffix: &str) -> &'static str` | Returns a static voice ID from known persona/suffix pairs; fallback `"V-007-P"` if pair not listed (intended to be unreachable). |
| `pub fn voice_id_for_persona(persona: &str) -> &'static str` | Maps persona name to static voice ID: `"lucidota"→"V-013"`, `"archivist"→"V-021"`, `"wreck"→"V-034"`, `"captain"→"V-042"`, else `"V-007"` (Indy). |
| `pub enum ScullyEra` | Era‑specific base prosody; variants `Rookie`, `Prime` (default), `Veteran`. |
| `impl ScullyEra { pub fn parse_label(s: &str) -> Self }` | Case‑insensitive parsing: accepts `"rookie"|"young"|"1993"`→Rookie, `"veteran"|"older"|"old"|"2024"`→Veteran, else Prime. |
| `impl ScullyEra { fn base(self) -> (f32,f32,u64,bool,&'static str) }` | Returns era‑dependent tuple `(rate, pitch, pause_ms, breath, suffix)`. |
| `pub enum Tone` | Delivery tone: `Dry` (default), `Clinical`, `Warm`, `Steel`. |
| `impl Tone { pub fn parse_label(s: &str) -> Self }` | Case‑insensitive parsing: `"clinical"`→Clinical, `"warm"`→Warm, `"steel"`→Steel, else Dry. |

---

### 2. EVIDENCE VIOLATIONS

- **VoiceProvenance struct** (lines ~45‑55 in snippet) stores `epistemic_state: EpistemicStatus` but contains **no evidence identifier**. Consequently, code could set `epistemic_state` to `Proven` or `Verified` without attaching an evidence path, violating the rule that a proven claim must have an evidence trail.  

*Citation:* lines defining `VoiceProvenanc
