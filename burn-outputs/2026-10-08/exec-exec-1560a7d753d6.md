# Burn execution exec-1560a7d753d6

- ts: 2026-10-08T20:44:21Z
- lane: nvidia
- task_id: task-668961330cc4
- kind: audit_rs (round 7)
- objective: audit indy-reads theater.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 59d44176165040bc
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17472
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1560a7d753d6"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1560a7d753d6.txt

## Output excerpt

**PUBLIC API TABLE**

| Item | Kind | Contract (inputs → outputs, invariants) |
|------|------|------------------------------------------|
| `TheaterEvent` | `pub enum` | Represents a real‑world event that drives presentation. Variants carry domain data (`Intent`, `Novelty`, `EpistemicStatus`, strings). No invariants beyond valid discriminant. |
| `Novelty` | `pub enum` | `Low` | `High`. Pure data; no invariants. |
| `TheaterCue` | `pub enum` | Serialisable cue sent to the browser. Fields: `Beat{ms:u64}`, `Speak{line:&'static str}`, `Gaze{target:&'static str}`, `Gesture{name:&'static str}`, `Reveal{what:&'static str}`, `Energy{delta:f32}` (delta must be -1.0‥1.0 by caller). |
| `ACK`, `UNCERTAIN`, … | `pub const &'static str` | Pre‑computed connective tissue strings; immutable, UTF‑8. |
| `TheaterEngine` | `pub struct` | Holds `intensity: f32` (0.0‥1.0). Invariant: `intensity` always clamped to [0,1]. |
| `TheaterEngine::new()` | `pub fn` → `Self` | Creates engine with `intensity = 0.0`. |
| `TheaterEngine::with_intensity(intensity: f32)` | `pub fn(f32) → Self` | Returns engine with `intensity` clamped to 0.0‥1.0. |
| `TheaterEngine::intensity(&self)` | `pub fn(&self) → f32` | Returns current intensity (0.0‥1.0). |
| `TheaterEngine::cues_for(&mut self, event: &TheaterEvent)` | `pub fn(&mut Self, &TheaterEvent) → Vec<TheaterCue>` | Consumes event, decays intensity (`*=0.5`), then returns deterministic cue vector. Side‑effect: updates `self.intensity` via `spend`/`beat`. No panics; all branches return a `Vec`. |

---

**EVIDENCE VIOLATIONS**

| Location (line approx.) | Issue | Why it breaks evidence‑path guarantee |
|--------------------------|-------|----------------------------------------|
| `TheaterEvent::VerdictReached { state: EpistemicStatus }` (line ≈ 31) | The engine can emit a `VerdictReached` event directly (e.g., from governor or tests) without a preceding `EvidenceFound`. The `EpistemicStatus` may be set to `Proven`/`Verified` without any evidence having been recorded, violating the rule that a proven claim must follow an evidence path. | No invariant forces `VerdictReached` to be preceded by `EvidenceFound`; the enum permits a standalone verdict. |
| (Potential) `TheaterEvent::CorrectionDetected { claim: String }` (line ≈ 38) | A correction can be logged without showing which evidence was contradicted; the system records the retraction but does not require an evidence cue that justified the original claim. | Missing link between claim and the evidence that was being corrected. |

*(Only the first violation is required for the table; the second is noted for completeness.)*

---

**PANIC SURFACES**

No `unwrap`, `expect`, `panic!`, or `unreachable!` appear in the provided source outside `#[cfg(test)]`. Hence **no panic surfaces** are detected in the visible code.

---

**TOP 3 RISKS**

| Rank | Risk | Concrete Remediation |
|------|------|----------------------|
| 1 | **VerdictReached without evidence** – could let the system label a c
