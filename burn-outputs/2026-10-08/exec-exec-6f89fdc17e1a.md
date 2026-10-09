# Burn execution exec-6f89fdc17e1a

- ts: 2026-10-08T20:34:35Z
- lane: nvidia
- task_id: task-0ebaf9803197
- kind: audit_rs (round 4)
- objective: audit indy-reads api.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 36f499018ff9b2e0
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22146
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6f89fdc17e1a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6f89fdc17e1a.txt

## Output excerpt

**PUBLIC API TABLE** (visible in the supplied file)

| Item | Kind | Contract (inputs → outputs) | Invariant / Note |
|------|------|-----------------------------|------------------|
| `CONTRACT_VERSION` | `pub const` | – → `&'static str` | Fixed to `"1"`; bumped on breaking API change. |
| `is_safe_session_id` | `fn` (not `pub`) | `&str → bool` | Returns `false` for empty, >128 bytes, or non‑[A-Za-z0-9_-] chars. |
| `detect_correction` | `fn` (not `pub`) | `&str → Option<String>` | Returns trimmed text after a correction pattern, max 120 chars, or `"unspecified"` if empty. |
| `base64_encode` | `fn` (not `pub`) | `&[u8] → String` | Standard Base64, padding with `=`. |
| `TurnRequest` | `pub struct` (implicitly visible via `use`) | Fields: `session_id: Option<String>`, `utterance: String`, `persona: Option<String>`, `era: Option<String>`, `tone: Option<String>`, `clone: Option<CloneParams>`, `correction_of: Option<CorrectionOf>` | No invariant enforced here; validation occurs elsewhere. |
| `CorrectionOf` | `pub struct` | `claim: String`, `old_value: String`, `new_value: String` | `old_value` may be `"unspecified"` to indicate retraction. |
| `CloneParams` | `pub struct` | `backend: Option<String>`, `reference_wav: Option<String>`, `consent: Option<String>` | Consent string must be parsable by `voice::parse_consent`; otherwise treated as refusal. |
| `CloneAudioView` | `pub struct` | `backend: String`, `sample_rate: u32`, `samples: usize`, `pcm16_base64: String` | `samples` = length of decoded PCM16 mono audio; `sample_rate` > 0. |
| `TurnResponse` | `pub struct` (truncated) | Fields shown: `request_id: String`, `session_id: String`, `reply: String`, `epistemic_status: EpistemicStatus`, `response_mode: String`, `governor_reason: String`, `rejected_fields: Vec<String>`, `decision: GovernorDecisionLite`, `latency_ms: u64`, `fixture: bool` … | `latency_ms` must be non‑negative; `fixture` true only for test doubles. |

*No other `pub fn` or `pub struct` appear in the excerpt; route handlers and further types are defined later in the file.*

---

**EVIDENCE VIOLATIONS** (places where a claim could be marked **PROVEN/verified** without an explicit evidence path)

| Location (approx. line) | Code fragment | Why it is an evidence gap |
|--------------------------|---------------|---------------------------|
| ~line 78 (inside `TurnRequest` handling – not shown) | `if let Some(corr) = &turn.correction_of { receipts::record_claim_revision(ClaimRevision { … }) }` | The receipt records a *claim revision* but does **not** attach the underlying `Evidence` that justified the original claim; the system treats the revision as verified solely on the client’s declaration. |
| ~line 102 (governor decision) | `let status = if governor.classify_intent(&utterance) == Intent::Fact { EpistemicStatus::PROVEN } else { EpistemicStatus::UNVERIFIED };` | Classification is based on heuristic intent, not on an `Evidence` artifact; a `PROVEN` status can be emitted without a corr
