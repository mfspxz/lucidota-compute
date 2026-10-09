# Burn execution exec-8908c8263c2d

- ts: 2026-10-08T20:54:13Z
- lane: nvidia
- task_id: task-a8f39b1a2f49
- kind: audit_rs (round 10)
- objective: audit indy-reads avatar.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b5fdb795f955e6eb
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23858
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8908c8263c2d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8908c8263c2d.txt

## Output excerpt

**INTERNAL REASONING (≤300 tokens)**  
Scanned the file for public items, evidence‑logic gaps, panics, and risks. No `unwrap`/`expect`/`panic!` found outside tests. Identified where “PROVEN” overlay is set purely from `EpistemicStatus::Proven` without checking an actual evidence trail. Noted timing constant and tag‑stripper limitations. Chose three highest‑impact issues.

---

### 1. PUBLIC API TABLE  

| Item | Signature | Contract (inputs → outputs, invariants) |
|------|-----------|------------------------------------------|
| `pub enum Viseme` | – | Deterministic mouth‑shape enum; `as_char()` returns the corresponding letter. |
| `pub fn Viseme::as_char(self) -> char` | `self → char` | Returns `'A'..'H','X'` matching the variant; pure, no panic. |
| `pub enum Emotion` | – | Six‑state enum; `Debug`, `Clone`, `Copy`, `PartialEq`, `Eq`, `Serialize`, `Deserialize`. |
| `pub enum Gesture` | – | Nine‑state enum; same derives as `Emotion`. |
| `pub struct AvatarState` | – | Holds `emotion: Emotion`, `gesture: Gesture`, `epistemic_overlay: Option<String>`, `speaking: bool`. No invariants enforced; caller must ensure overlay does not overstate certainty. |
| `pub fn derive_avatar(epistemic: EpistemicStatus, intent: Intent, speaking: bool) -> AvatarState` | `(EpistemicStatus, Intent, bool) → AvatarState` | Maps epistemic status + intent → emotion/gesture/overlay; if `speaking` true and gesture is `Listen`/`Think`, forces `Idle`. Overlay set to `"PROVEN"`, `"DISPROVEN"`, or `"UNKNOWN"` strings exactly matching the epistemic variant. |
| `pub fn viseme_timeline(text: &str) -> Vec<(u64, Viseme)>` | `&str → Vec<(u64, Viseme)>` | Starts at t=0, adds 70 ms per char, coalesces repeated visemes, ends with a rest `(t, Viseme::X)`. Input may contain `[...]` tags; they are stripped. Output never empty (at least the final rest). |
| `pub struct AvatarTransition` | – | Serializable record of a state change; fields are `String` copies of the enum debug representations. |
| `pub impl AvatarTransition::new(from: &AvatarState, to: &AvatarState, trigger: &str) -> AvatarTransition` | `(&AvatarState, &AvatarState, &str) → AvatarTransition` | Formats `from`/`to` emotion and gesture via `{:?}`, copies `trigger`, hard‑codes `authorized_by = "governor"`. No panic; allocations only from `format!`/`to_string`. |

*(Non‑pub helpers `char_to_viseme` and `strip_tags` omitted per spec.)*  

---

### 2. EVIDENCE VIOLATIONS  

| Location (approx. line) | Code snippet | Why it’s an evidence gap |
|--------------------------|--------------|--------------------------|
| ~45 (inside `derive_avatar`) | `EpistemicStatus::Proven => (Emotion::Neutral, Gesture::Nod, Some("PROVEN".to_string()))` | The overlay `"PROVEN"` is emitted solely because the governor reports `Proven`. No check that an actual evidence path (e.g., a proof ledger entry) exists; a faulty governor could assert `Proven` without evidence, and the avatar would falsely convey verified certainty. |
| ~48 (Disproven branch) | `Em
