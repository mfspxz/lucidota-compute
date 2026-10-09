# Burn execution exec-3fa0d43defb8

- ts: 2026-10-08T20:57:56Z
- lane: nvidia
- task_id: task-e39484cc799e
- kind: audit_rs (round 11)
- objective: audit indy-reads theater.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0540afffa9aeb626
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 52874
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3fa0d43defb8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3fa0d43defb8.txt

## Output excerpt

**PUBLIC API TABLE**

| Item | Contract (inputs → outputs, invariants) |
|------|------------------------------------------|
| `pub enum TheaterEvent` | Represents a real‑world event that drives presentation. Variants carry associated data (e.g., `UserQuery { intent: Intent }`). No invariants beyond those of the carried types. |
| `pub enum Novelty` | Discriminant for evidence novelty (`Low` or `High`). Exhaustive, copyable. |
| `pub enum TheaterCue` | Deterministic UI/behaviour cue. Fields: `Beat { ms: u64 }`, `Speak { line: &'static str }`, `Gaze { target: &'static str }`, `Gesture { name: &'static str }`, `Reveal { what: &'static str }`, `Energy { delta: f32 }`. All `&'static str` point to compile‑time constants; `delta ∈ [-1.0,1.0]` by convention. |
| `pub const ACK, UNCERTAIN, …` | String literals (`&'static str`) used as canned connective tissue. No runtime invariants. |
| `pub struct TheaterEngine { intensity: f32 }` | Holds recent dramatic intensity in range `[0.0,1.0]`. Invariant: `0.0 ≤ intensity ≤ 1.0`. |
| `pub fn new() -> Self` | Returns `TheaterEngine` with `intensity = 0.0`. |
| `pub fn with_intensity(intensity: f32) -> Self` | Clamps input to `[0.0,1.0]` and stores it. |
| `pub fn intensity(&self) -> f32` | Returns current intensity (read‑only). |
| `fn beat(&self, dramatic_ms: u64) -> u64` | If `intensity > 0.6` returns `min(dramatic_ms,150)`, else returns `dramatic_ms`. Pure function; no side‑effects. |
| `fn afford_speak(&self, cost: f32) -> bool` | Returns true iff `intensity + cost ≤ 1.0`. Pure. |
| `fn spend(&mut self, cost: f32)` | Increments `intensity` by `cost`, clamping at `1.0`. Maintains invariant. |
| `pub fn cues_for(&mut self, event: &TheaterEvent) -> Vec<TheaterCue>` | Decays intensity (`*=0.5`), then, based on `event`, pushes deterministic cues (Beat, Gaze, Speak, etc.) and updates intensity via `spend`. Returns the cue vector in the order the browser should apply them. Guarantees: output cues only use the predefined constants; intensity stays in `[0.0,1.0]`. |

---

**EVIDENCE VIOLATIONS**

| Location (line) | Description |
|-----------------|-------------|
| `TheaterEvent::VerdictReached { state: EpistemicStatus }` (declared line ~30) | The event can be emitted to signal a proven/verified verdict, yet the file contains **no** handling for `VerdictReached` in `cues_for` (the match is truncated). Thus a claim may be recorded as PROVEN without an explicit evidence path (no preceding `EvidenceFound` or similar). |
| *No other explicit evidence‑recording code appears in the excerpt.* | — |

*(If the file continues with a match arm for `VerdictReached` that does not reference any evidence‑gathering cue, the same violation applies.)*

---

**PANIC SURFACES**

| Location | Severity | Fix |
|----------|----------|-----|
| *None found* – the excerpt contains no `unwrap`, `expect`, `panic!`, or `unreachable!` outside `#[cfg(test)]`. | — | — |

---

**TOP 3 RISKS & REMEDIATIONS**

| # | Risk | Why it’s consequential | Conc
