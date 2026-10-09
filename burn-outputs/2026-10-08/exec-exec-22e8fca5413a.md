# Burn execution exec-22e8fca5413a

- ts: 2026-10-08T20:47:49Z
- lane: nvidia
- task_id: task-089f29c2656b
- kind: audit_rs (round 8)
- objective: audit indy-reads avatar.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 413cab15ca09f4a7
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27390
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-22e8fca5413a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-22e8fca5413a.txt

## Output excerpt

**PUBLIC API TABLE**

| Item | Contract (inputs → outputs, invariants) |
|------|------------------------------------------|
| `pub enum Viseme` | Deterministic mouth‑shape enum; values `A`‑`H` + `X`. No invariants beyond exhaustiveness. |
| `pub enum Emotion` | Enum of six affective states; `Neutral` is default. No extra invariants. |
| `pub enum Gesture` | Enum of nine body‑language signals; `Idle` is default. No extra invariants. |
| `pub struct AvatarState` | `{ emotion: Emotion, gesture: Gesture, epistemic_overlay: Option<String>, speaking: bool }`. Invariant: `epistemic_overlay` mirrors governor epistemic state exactly (set only by `derive_avatar`). |
| `pub struct AvatarTransition` | `{ from_emotion, to_emotion, from_gesture, to_gesture, trigger, authorized_by: String }`. Invariant: all string fields are human‑readable labels derived from enum `Debug` forms; `authorized_by` is always `"governor"`. |
| `pub fn derive_avatar(epistemic: EpistemicStatus, intent: Intent, speaking: bool) -> AvatarState` | Maps governor epistemic status + intent → `(emotion, gesture, overlay)`. If `speaking` true and gesture is `Listen` or `Think`, forces `gesture = Idle`. Returns `AvatarState` with `speaking` copied from input. |
| `pub fn viseme_timeline(text: &str) -> Vec<(u64, Viseme)>` | Starts at `t=0`, walks characters (tags stripped), emits `(time, viseme)` on change, adds 70 ms per char, ends with `(final_t, Viseme::X)`. Invariant: timestamps are non‑decreasing; final viseme is always rest (`X`). |
| `pub impl Viseme { pub fn as_char(self) -> char }` | Returns the uppercase letter label (`'A'`..`'H'`, `'X'`). No side effects. |

---

**EVIDENCE VIOLATIONS**

*None found.* All claims about proven/disproven/unknown states are derived directly from the governor’s `EpistemicStatus`; no hard‑coded `"PROVEN"` appears without an epistemic source.

---

**PANIC SURFACES**

*None.* No `unwrap`, `expect`, `panic!`, or `unreachable!` outside `#[cfg(test)]`.

---

**TOP 3 RISKS & REMEDIATIONS**

| # | Risk (location) | Why consequential | Deterministic CI check (smallest fix) |
|---|-----------------|-------------------|--------------------------------------|
| 1 | **Gesture override** – lines 44‑48 in `derive_avatar` (`if speaking && matches!(gesture, Gesture::Listen | Gesture::Think) { Gesture::Idle }`). When speaking, legitimate listening/thinking gestures are forcibly turned to `Idle`, potentially hiding the avatar’s intent. | Misrepresents governor intent; could mislead users about the agent’s focus. | Add a unit test: `assert_eq!(derive_avatar(EpistemicStatus::Unknown, Intent::Question, true).gesture, Gesture::Listen);` (expect original gesture, not `Idle`). If test fails, adjust logic (e.g., map to a speaking‑specific gesture instead of `Idle`). |
| 2 | **Viseme fallback** – line 84 in `char_to_viseme` (`_ => Viseme::F`). Unmapped characters (including punctuation, symbols, non‑ASCII) default to `Viseme::F` (relaxed open neutral), which may produce inaccurate
