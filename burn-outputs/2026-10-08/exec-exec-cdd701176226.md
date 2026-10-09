# Burn execution exec-cdd701176226

- ts: 2026-10-08T20:57:32Z
- lane: nvidia
- task_id: task-d3fc106e01f7
- kind: audit_rs (round 11)
- objective: audit indy-reads diarize.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 72d8e9dfc6af2887
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19467
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-cdd701176226"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-cdd701176226.txt

## Output excerpt

**PUBLIC API TABLE**  
| Item | Kind | One‑line contract (inputs → outputs, invariants) |
|------|------|---------------------------------------------------|
| `SpeakerSegment` | `pub struct` | Holds a timed speech span: `speaker_id`, `speaker_label`, `started_at_ms ≤ ended_at_ms`, `text`, and `source` (`"turn"` or `"audio"`). |
| `Diarizer::diarize_turn` | `pub trait fn` | Given a known speaker (`speaker_id`, `label`), text, and timestamps, returns a `SpeakerSegment` with `source = "turn"` and `ended_at_ms ≥ started_at_ms`. |
| `Diarizer::diarize_pcm` | `pub trait fn` | Given raw PCM, sample rate, and start‑time, returns `Vec<SpeakerSegment>`; honest single‑mic fallback yields one segment labeled `SPEAKER_00` with `source = "audio"` and duration = `len(pcm)*1000/sample_rate`. |
| `SingleMicDiarizer` | `pub struct` | Zero‑size type implementing `Diarizer`; provides the deterministic single‑mic behavior described above. |
| `speakers::USER_ID` | `pub const` | `&str = "spk0"` – the canonical speaker ID for the human user. |
| `speakers::USER_LABEL` | `pub const` | `&str = "SPEAKER_00"` – the canonical label for the human user. |
| `speakers::INDY_ID` | `pub const` | `&str = "indy"` – the speaker ID for the agent (INDY). |
| `speakers::INDY_LABEL` | `pub const` | `&str = "INDY"` – the label for the agent. |

---

**EVIDENCE VIOLations** (claims made without an evidence path)  

| Line | Claim / Comment | Why it lacks evidence | Suggested evidence path |
|------|----------------|-----------------------|------------------------|
| 31‑33 | “Honest single‑speaker attribution: without a diarization model we do NOT invent speaker changes. One mic, one human.” | No runtime check that the audio actually contains a single speaker; the claim is only a comment. | Add a property‑based test that feeds multi‑speaker synthetic audio (e.g., two tones) and asserts the output still contains exactly one segment (or fails loudly). |
| 45 | `let dur_ms = (pcm.len() as u64 * 1000) / sample_rate as u64;` – assumes correct duration calculation. | No validation that the computed duration matches actual audio length; overflow or rounding errors could silently produce wrong timestamps. | Add a const‑assert or unit test that checks the formula against known values (e.g., 16000 samples @ 16000 Hz → 1000 ms). |
| 48‑55 | Hard‑coded `speaker_id: "spk0".to_string()` and `speaker_label: "SPEAKER_00".to_string()` – assumes these are the only valid identifiers. | If the constants in `speakers` change, the struct drifts out of sync, violating the “well‑known speaker identities” claim. | Add a compile‑time check (e.g., `const _: () = assert!(SingleMicDiarizer {}.diarize_pcm(&[0], 16000, 0)[0].speaker_id == speakers::USER_ID);`) or a unit test that asserts equality. |
| 71‑73 (test) | “Labels are metadata. This test documents the invariant: nothing in the diarizer grants authority…” | The test only checks that the label is stored verbatim; it does not verify that the governor (outside t
