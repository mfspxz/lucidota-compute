# Burn execution exec-1463bce95a94

- ts: 2026-10-08T21:07:12Z
- lane: nvidia
- task_id: task-ceaa40126ba4
- kind: audit_rs (round 14)
- objective: audit indy-reads api.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3e3933313562aeaa
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22731
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1463bce95a94"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1463bce95a94.txt

## Output excerpt

**PUBLIC API TABLE**  
*(Only items marked `pub fn` or `pub struct` that are visible in the supplied excerpt)*  

| Symbol | Kind | One‑line contract (inputs → outputs, key invariants) |
|--------|------|------------------------------------------------------|
| `CONTRACT_VERSION` | `pub const` | `&str` – immutable API contract version; bumped on any breaking route/schema change. |
| *(none)* | – | No other `pub fn` or `pub struct` appear in the provided fragment. (If additional handlers exist below the truncation they should be listed here.) |

---

**EVIDENCE VIOLATIONS**  
*(Locations where a claim could be recorded as `PROVEN`/`verified` without an explicit evidence trail)*  

| Line* | Code fragment | Why it is an evidence gap | Suggested evidence hook |
|------|---------------|---------------------------|--------------------------|
| 78‑84 | `fn detect_correction(utterance: &str) -> Option<String>` – returns a corrected value that is later used to build a `ClaimRevision` (see governor logic not shown). | The function infers a correction from plain‑text patterns and returns a `String` that the governor treats as a verified claim, yet no `Evidence` struct is attached to the correction. | Wrap the return value in `Evidence::new(corrected_text, EvidenceSource::ClientCorrection { pattern: … })` before handing it to the governor. |
| 112‑118 | `fn base64_encode(bytes: &[u8]) -> String` – used to encode cloned audio for `CloneAudioView`. | The audio payload is transmitted as base64 but no receipt records the provenance of the cloned voice (consent, backend, reference WAV). | Emit a `Receipt::new(ClaimRevision::VoiceClone { backend, consent_hash, reference_wav_hash })` immediately after successful cloning. |
| 150‑155 *(approx.)* | Handler that builds `TurnResponse` (not shown) – fills `epistemic_status` and `governor_reason`. | The response can contain `EpistemicStatus::Proven` without the handler checking that a `Receipt` linking the claim to evidence was persisted. | Before setting `EpistemicStatus::Proven`, assert `state.receipts.contains(&claim_id)` or attach a fresh `Receipt`. |

\*Line numbers are approximate, based on the visible excerpt (counting from the first line of the file).

---

**PANIC SURFACES**  
*(All `unwrap`, `expect`, `panic!`, `unreachable!` outside `#[cfg(test)]`)*  

| Line* | Code fragment | Severity | One‑line fix |
|------|---------------|----------|--------------|
| 94 | `let b1 = *chunk.get(1).unwrap_or(&0) as u32;` | Low | Replace with `let b1 = chunk.get(1).copied().unwrap_or(0) as u32;` (still safe, but makes intent explicit). |
| 95 | `let b2 = *chunk.get(2).unwrap_or(&0) as u32;` | Low | Same as above: `let b2 = chunk.get(2).copied().unwrap_or(0) as u32;` |
| *(none)* | No other `unwrap`/`expect`/`panic!`/`unreachable!` found in the visible fragment. | – | – |

---

**TOP 3 RISKS**  

| Rank | Risk description | Concrete remediation (smallest deterministic check) |
|------|------------------|----------------------
