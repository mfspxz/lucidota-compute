# Burn execution exec-b3b92698109e

- ts: 2026-10-08T20:28:22Z
- lane: nvidia
- task_id: task-1bd1bb380c42
- kind: audit_rs (round 2)
- objective: audit indy-reads diarize.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 03a90617bd8fa219
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20033
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b3b92698109e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b3b92698109e.txt

## Output excerpt

**PUBLIC API TABLE**

| Item | Kind | Contract (inputs → outputs, invariants) |
|------|------|------------------------------------------|
| `SpeakerSegment` | `pub struct` | Holds a timed utterance: `speaker_id` (internal ID), `speaker_label` (display text), `started_at_ms`/`ended_at_ms` (Unix ms, monotonic, `ended >= started`), `text` (transcript), `source` (`"turn"` or `"audio"`). No behavior; pure data. |
| `Diarizer::diarize_turn` | `pub trait method` | Given a known turn (`speaker_id`, `speaker_label`, `text`, timestamps), returns a `SpeakerSegment` with those fields copied, `source = "turn"`, and `ended_at_ms` clamped to `>= started_at_ms`. No audio processing; assumes caller knows speaker. |
| `Diarizer::diarize_pcm` | `pub trait method` | Given raw PCM slice, sample rate, and start timestamp, returns `Vec<SpeakerSegment>`. Honest single‑mic fallback: if `pcm` empty or `sample_rate == 0` → `Vec::new()`; otherwise one segment labelled `SPEAKER_00` covering the whole buffer (`duration = len*1000/sample_rate`). No speaker change inference. |
| `SingleMicDiarizer` | `pub struct` | Zero‑size implements `Diarizer`. Provides the honest fallback described above. |
| `speakers::USER_ID`, `USER_LABEL`, `INDY_ID`, `INDY_LABEL` | `pub const` | String literals used by tests and callers: `"spk0"`, `"SPEAKER_00"`, `"indy"`, `"INDY"`. No runtime semantics. |

---

**EVIDENCE VIOLATIONS** (claims that could be marked PROVEN without an evidence trail)

| Line | Claim / Issue | Why it lacks evidence |
|------|---------------|-----------------------|
| 23‑24 | `source: "turn".to_string()` (in `diarize_turn`) | The method asserts the label came from the dialogue path, but there is no check that the caller actually invoked the turn‑diary path; a malicious or mistaken caller could pass audio‑derived data and still get `"turn"`. |
| 38‑39 | `source: "audio".to_string()` (in `diarize_pcm`) | Same as above: the method tags the segment as audio‑derived without verifying that the PCM indeed originated from an audio capture (e.g., could be synthetic data). |
| 45‑46 | Comment: “Honest single‑speaker attribution: without a diarization model we do NOT invent speaker changes.” | The implementation assumes a single human speaker per mic, but provides no runtime validation (e.g., energy‑based voice activity detection) to support that claim; a multi‑speaker recording would violate the claim silently. |
| 58‑60 | `speakers` module constants presented as “well‑known speaker identities”. | The constants are just strings; nothing in the code guarantees they correspond to the actual speaker on the microphone or that they are unique. No evidence path ties them to authentication or authorization. |

---

**PANIC SURFACES**  
*No `unwrap`, `expect`, `panic!`, or `unreachable!` found outside `#[cfg(test)]`. Hence none to report.*

---

**TOP 3 RISKS & REMEDIATIONS**

| # | Risk | Consequence if exploited | Smallest deterministic CI check |
|---|------|--------------------------|---
