# Burn execution exec-e6c0eedf9ee5

- ts: 2026-10-08T20:54:13Z
- lane: nvidia
- task_id: task-211659af09d6
- kind: audit_rs (round 10)
- objective: audit indy-reads diarize.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f4b3585518220414
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18693
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e6c0eedf9ee5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e6c0eedf9ee5.txt

## Output excerpt

**PUBLIC API TABLE**

| Item | Kind | Contract (inputs → outputs, invariants) |
|------|------|------------------------------------------|
| `SpeakerSegment` | `pub struct` | Holds a timed utterance: `speaker_id` (internal ID), `speaker_label` (display text), `started_at_ms`/`ended_at_ms` (Unix ms, monotonic, `ended ≥ started`), `text` (utterance), `source` (`"turn"` or `"audio"`). No behavior; data‑only. |
| `Diarizer` | `pub trait` | `fn diarize_turn(&self, speaker_id: &str, speaker_label: &str, text: &str, started_at_ms: u64, ended_at_ms: u64) -> SpeakerSegment` – labels a known dialogue turn; returns a `SpeakerSegment` with `source = "turn"` and preserves times (clamping `ended ≥ started`).<br>`fn diarize_pcm(&self, pcm: &[i16], sample_rate: u32, started_at_ms: u64) -> Vec<SpeakerSegment>` – labels raw PCM; for single‑mic without model returns exactly one segment labelled `SPEAKER_00` covering the audio duration; returns `Vec::new()` for empty PCM or zero sample rate. Implementations must be `Send + Sync`. |
| `SingleMicDiarizer` | `pub struct` | Zero‑size implementation of `Diarizer`. `diarize_turn` copies fields, clamps `ended_at_ms`. `diarize_pcm` computes duration as `(pcm.len()*1000)/sample_rate` and returns one segment with `speaker_id = "spk0"`, `speaker_label = "SPEAKER_00"`, `source = "audio"`. |
| `speakers::USER_ID` | `pub const` | `&str = "spk0"` – canonical user speaker ID. |
| `speakers::USER_LABEL` | `pub const` | `&str = "SPEAKER_00"` – canonical user label. |
| `speakers::INDY_ID` | `pub const` | `&str = "indy"` – canonical agent speaker ID. |
| `speakers::INDY_LABEL` | `pub const` | `&str = "INDY"` – canonical agent label. |

---

**EVIDENCE VIOLATIONS** (claims in comments/docstrings lacking a verification path in this file)

| Line | Claim / Comment | Why it lacks evidence |
|------|-----------------|-----------------------|
| 7 | “agent turns are labeled INDY by construction (they come from our own response path, not from audio).” | No test or code shows the turn *origin*; only verifies `source = "turn"` (line 71). |
| 9 | “The governor never trusts a speaker label for authority — labels are descriptive metadata for the transcript, not credentials.” | The file only contains a test that the label is kept verbatim (line 108); it does **not** show the governor’s decision logic or that the label is never used as authority. |
| 14 | “One microphone = one human speaker (SPEAKER_00).” | The implementation assumes this, but the only evidence is the test for PCM output (line 94); there is no proof that the assumption holds for all possible audio inputs (e.g., overlapping speech). |

---

**PANIC SURFACES**  
*No `unwrap`, `expect`, `panic!`, or `unreachable!` appear outside `#[cfg(test)]`. Hence none to report.*

---

**TOP 3 RISKS**

| # | Risk | Concrete Remediation |
|---|------|----------------------|
| 1 | **Unvalidated `source` field** – callers could set arbitrary strings, breaking downstream assumptions that only `"turn"` 
