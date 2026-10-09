# Burn execution exec-ef5de7085b3d

- ts: 2026-10-08T21:10:34Z
- lane: nvidia
- task_id: task-f9e5e5cd2fa9
- kind: audit_rs (round 15)
- objective: audit indy-reads diarize.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1368e593dc40154b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16504
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ef5de7085b3d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ef5de7085b3d.txt

## Output excerpt

**PUBLIC API TABLE**

| Item | Kind | Contract (inputs → outputs, invariants) |
|------|------|------------------------------------------|
| `SpeakerSegment` | `pub struct` | Holds a timed speaker turn: `speaker_id`, `speaker_label`, `started_at_ms`, `ended_at_ms` (monotonic, `ended_at_ms ≥ started_at_ms`), `text`, `source` (`"turn"` or `"audio"`). |
| `Diarizer::diarize_turn` | `pub trait method` | `(&self, speaker_id: &str, speaker_label: &str, text: &str, started_at_ms: u64, ended_at_ms: u64) → SpeakerSegment`. Returns a segment with the supplied IDs/labels, timestamps clamped so `ended_at_ms ≥ started_at_ms`, and `source = "turn"`. |
| `Diarizer::diarize_pcm` | `pub trait method` | `(&self, pcm: &[i16], sample_rate: u32, started_at_ms: u64) → Vec<SpeakerSegment>`. If `pcm` empty or `sample_rate == 0` returns `Vec::new()`. Otherwise returns a single segment labeled `SPEAKER_00` covering `[started_at_ms, started_at_ms + duration_ms]` where `duration_ms = (pcm.len() as u64 * 1000) / sample_rate as u64`. `source = "audio"`, `text` empty. |
| `SingleMicDiarizer` | `pub struct` | Zero‑size type implementing `Diarizer`. Provides the honest single‑mic behavior described above. |
| `speakers::USER_ID` | `pub const` | `&str = "spk0"` – identifier for the human user. |
| `speakers::USER_LABEL` | `pub const` | `&str = "SPEAKER_00"` – label for the human user. |
| `speakers::INDY_ID` | `pub const` | `&str = "indy"` – identifier for the agent. |
| `speakers::INDY_LABEL` | `pub const` | `&str = "INDY"` – label for the agent. |

---

**EVIDENCE VIOLATIONS** (places where a claim is made without an evidential path in the code)

| Line | Claim / Comment | Missing Evidence |
|------|-----------------|------------------|
| 7‑9  | “The governor never trusts a speaker label for authority — labels are descriptive metadata …” | No runtime check or type‑system restriction preventing the governor (or any caller) from treating `speaker_label` as authority. |
| 23   | “source: … 'turn' (dialogue path) or 'audio' (model).” | The field is set by the diarizer but nothing validates that the value truly matches the provenance; a malicious caller could set any string. |
| 33‑34| “deterministic, honest about its limits. One microphone = one human speaker (SPEAKER_00);” | Honesty is asserted but not proven; the implementation simply assumes a single speaker without any audio analysis to verify the assumption. |
| 48   | “text: String::new(), // transcription fills this in downstream” | No guarantee that downstream will fill `text`; the struct permits empty text indefinitely, violating any expectation that a segment contains transcribed content. |
| 58‑60| `pub const USER_ID`, `USER_LABEL`, `INDY_ID`, `INDY_LABEL` | The constants are presented as “well‑known speaker identities” but the code never enforces that only these IDs/labels are used; any caller may pass arbitrary strings. |

---

**PANIC SURFACES**  
*No `unwrap`, `expect`, `panic!`, or `unreachable!` appear outside `#[c
