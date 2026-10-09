# Burn execution exec-f2cdf8bb37eb

- ts: 2026-10-08T20:34:55Z
- lane: nvidia
- task_id: task-4b8b110f92c4
- kind: audit_rs (round 4)
- objective: audit indy-reads diarize.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e998277ec1825718
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24872
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f2cdf8bb37eb"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f2cdf8bb37eb.txt

## Output excerpt

**PUBLIC API TABLE**  
| Item | Kind | Contract (inputs → outputs, invariants) |
|------|------|------------------------------------------|
| `SpeakerSegment` | `pub struct` | Holds a diarized span. Fields are set by constructors; no runtime invariants enforced (timestamps, strings, source). |
| `Diarizer` | `pub trait` | `fn diarize_turn(&self, speaker_id: &str, speaker_label: &str, text: &str, started_at_ms: u64, ended_at_ms: u64) -> SpeakerSegment` – returns a segment with given IDs/labels, timestamps clamped so `ended_at_ms >= started_at_ms`, source = `"turn"`.<br>`fn diarize_pcm(&self, pcm: &[i16], sample_rate: u32, started_at_ms: u64) -> Vec<SpeakerSegment>` – returns vector of segments; for empty pcm or zero sample_rate returns `Vec::new()`. |
| `SingleMicDiarizer` | `pub struct` | Zero‑sized implementer of `Diarizer`. Provides deterministic, honest single‑speaker behavior: `diarize_turn` copies inputs; `diarize_pcm` creates one segment labelled `"SPEAKER_00"` with duration derived from pcm length and sample rate. |
| `speakers::USER_ID`, `speakers::USER_LABEL`, `speakers::INDY_ID`, `speakers::INDY_LABEL` | `pub const` (inside `pub mod speakers`) | String literals used in tests; represent known speaker identities for the Indy_Reads session. |

---

**EVIDENCE VIOLATIONS** (claims lacking a verifiable evidence path)  

| Line | Claim | Missing evidence |
|------|-------|------------------|
| 9 | “deterministic, honest about its limits.” | No test or type‑level guarantee that the implementation is deterministic or that it never exceeds its limits. |
| 12‑13 | “The governor never trusts a speaker label for authority — labels are descriptive metadata …” | No runtime check or type system restriction preventing misuse of `speaker_label` as authority; only a comment. |
| 20‑21 | “How the label was produced: 'turn' (dialogue path) or 'audio' (model).” | `source` field is a free `String`; nothing enforces the two allowed values. |
| 24 | “Timestamps are unix millis, monotonic per session.” | No validation that `started_at_ms <= ended_at_ms` (only a `max` in `diarize_turn`) and no monotonicity check across segments. |
| 46 | “Honest single‑speaker attribution: without a diarization model we do NOT invent speaker changes.” | Although the code returns one segment, the claim is not backed by a test that asserts no extra segments are ever produced under any input (e.g., weird sample rates). |
| 58‑59 | “text: String::new(), // transcription fills this in downstream” | No guarantee that downstream will fill `text`; the struct permits empty text indefinitely. |

---

**PANIC SURFACES**  
*No `unwrap`, `expect`, `panic!`, or `unreachable!` appear outside `#[cfg(test)]`. Hence no panic surfaces to report.*

---

**TOP 3 RISKS**  

| # | Risk | Why it matters | Concrete remediation |
|---|------|----------------|----------------------|
| 1 | **Speaker label mistakenly used as authority** – The contract claims labels are “descriptive metadata, not credentials
