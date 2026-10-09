# Burn execution exec-8cbf4bb26359

- ts: 2026-10-08T21:04:07Z
- lane: nvidia
- task_id: task-3dca9b121475
- kind: audit_rs (round 13)
- objective: audit indy-reads diarize.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c548ee5f4af975ea
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21444
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8cbf4bb26359"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8cbf4bb26359.txt

## Output excerpt

**INTERNAL REASONING (≤300 tokens)**  
- Scan file for pub items → API table.  
- Find comments stating guarantees without proof → evidence violations.  
- Search for `unwrap`, `expect`, `panic!`, `unreachable!` outside tests → panic surfaces.  
- Judge impact → top 3 risks.  
- Weakest claim: “labels are descriptive metadata, not credentials.” Show it can be broken by downstream misuse; propose making label opaque or adding validation.

---

### 1. PUBLIC API TABLE
| Item | Contract (inputs → outputs, invariants) |
|------|------------------------------------------|
| `pub struct SpeakerSegment` | Holds a timed utterance: `speaker_id`, `speaker_label`, `started_at_ms`, `ended_at_ms`, `text`, `source` ("turn" or "audio"). No invariants enforced by struct. |
| `pub trait Diarizer` | `fn diarize_turn(&self, speaker_id: &str, speaker_label: &str, text: &str, started_at_ms: u64, ended_at_ms: u64) -> SpeakerSegment` – returns a segment with given IDs/labels, timestamps clamped so `ended ≥ started`. `fn diarize_pcm(&self, pcm: &[i16], sample_rate: u32, started_at_ms: u64) -> Vec<SpeakerSegment>` – returns audio‑derived segments; honest single‑speaker fallback when no model. |
| `pub struct SingleMicDiarizer` | Zero‑size type implementing `Diarizer`. `diarize_turn` copies inputs, clamps end time, source = "turn". `diarize_pcm` returns one segment labeled `SPEAKER_00` (or empty if PCM empty or sample_rate 0). |
| `pub mod speakers` | Constants: `USER_ID="spk0"`, `USER_LABEL="SPEAKER_00"`, `INDY_ID="indy"`, `INDY_LABEL="INDY"` – intended well‑known IDs for the session. |

---

### 2. EVIDENCE VIOLATIONS  
Claims stated as facts without an evidence path (proof, test, or contract):

| Line | Claim | Missing Evidence |
|------|-------|-------------------|
| 5 | “deterministic, honest about its limits.” | No proof of determinism or honesty; only implementation shown. |
| 8 | “One microphone = one human speaker (SPEAKER_00).” | No evidence that audio cannot contain multiple speakers; assumption only. |
| 9 | “agent turns are labeled INDY by construction (they come from our own response path, not from audio).” | No guarantee that the caller always provides the INDY label; relies on external contract. |
| 14 | “The governor never trusts a speaker label for authority — labels are descriptive metadata for the transcript, not credentials.” | No mechanism preventing authority use; only a comment and a test that shows label is kept verbatim. |
| 30 (comment) | “Honest single-speaker attribution: without a diarization model we do NOT invent speaker changes.” | No test verifying that a multi‑speaker PCM stream is not split; only single‑speaker test. |

---

### 3. PANIC SURFACES  
No `unwrap`, `expect`, `panic!`, or `unreachable!` outside `#[cfg(test)]`.  
**Severity:** none.

---

### 4. TOP 3 RISKS  

| Risk | Why it’s consequential | Remediation |
|------|------------------------|-------------|
| **R1 – Label‑as‑authority misuse** (lines 14, 58‑66) | The comment cla
