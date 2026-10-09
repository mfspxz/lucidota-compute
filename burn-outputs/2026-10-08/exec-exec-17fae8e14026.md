# Burn execution exec-17fae8e14026

- ts: 2026-10-08T20:41:20Z
- lane: nvidia
- task_id: task-05be0a051415
- kind: audit_rs (round 6)
- objective: audit indy-reads diarize.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 15a4652825e5991e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22219
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-17fae8e14026"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-17fae8e14026.txt

## Output excerpt

**PUBLIC API TABLE**

| Item | Kind | Contract (inputs → outputs, invariants) |
|------|------|------------------------------------------|
| `SpeakerSegment` | `pub struct` | Fields: `speaker_id:String`, `speaker_label:String`, `started_at_ms:u64`, `ended_at_ms:u64`, `text:String`, `source:String`. Invariant: `ended_at_ms >= started_at_ms` (enforced by callers). |
| `Diarizer` | `pub trait` | `fn diarize_turn(&self, speaker_id:&str, speaker_label:&str, text:&str, started_at_ms:u64, ended_at_ms:u64) -> SpeakerSegment` – labels a known dialogue turn; output inherits the supplied IDs/labels and source=`"turn"`.<br>`fn diarize_pcm(&self, pcm:&[i16], sample_rate:u32, started_at_ms:u64) -> Vec<SpeakerSegment>` – labels raw PCM; for single‑mic honest impl returns one segment with `speaker_label="SPEAKER_00"` and `source="audio"`; invariant: returned segment’s duration = `pcm.len()*1000/sample_rate` ms. |
| `SingleMicDiarizer` | `pub struct` | Zero‑size type implementing `Diarizer`. Provides deterministic, “honest” behavior: no speaker‑change inference, labels come straight from inputs. |
| `speakers::USER_ID`, `speakers::USER_LABEL`, `speakers::INDY_ID`, `speakers::INDY_LABEL` | `pub const` | Well‑known identity strings for the Indy_Reads session; immutable, meant for use as inputs to `diarize_turn`. |
| `speakers` | `pub mod` | Namespace containing the above constants; no runtime behavior. |

---

**EVIDENCE VIOLATIONS** (claims that could be marked PROVEN without an evidence path)

| Line | Claim / Comment | Why it lacks evidence |
|------|-----------------|-----------------------|
| 9‑13 | Comment: “*labels are descriptive metadata for the transcript, not credentials*”. | No runtime check or type‑level guarantee prevents code elsewhere from treating `speaker_label` as authority. |
| 27‑30 | Comment: “*Honest single‑speaker attribution: without a diarization model we do NOT invent speaker changes*”. | The implementation trusts the assumption; no proof (e.g., model output, test beyond trivial silence) shows it never invents changes. |
| 55‑57 | Comment in test `test_speaker_label_is_not_authority`: “*labels are metadata … authority is still decided elsewhere*”. | Test only documents intent; no enforcement that the diarizer cannot be misused as a credential source. |
| 68‑70 | Comment: “*The governor never trusts a speaker label for authority*”. | Same as above – no mechanism in the crate to enforce the policy. |

---

**PANIC SURFACES** (outside `#[cfg(test)]`)

*None.* The file contains no `unwrap`, `expect`, `panic!`, or `unreachable!` calls in production code.

---

**TOP 3 RISKS**

| Rank | Risk | Concrete Remediation |
|------|------|----------------------|
| 1 | **Speaker label mistakenly used as authority** – the crate only documents that labels are metadata; nothing stops downstream code from treating them as credentials. | Introduce a newtype wrapper (e.g., `pub struct Label(String);`) that implements `Deref` but does **not** expose `AsRef<str
