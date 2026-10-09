# Burn execution exec-6daa5a1ce0c7

- ts: 2026-10-08T21:03:50Z
- lane: nvidia
- task_id: task-58411a61e384
- kind: audit_rs (round 13)
- objective: audit indy-reads api.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c90e2c63d5baea87
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20042
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6daa5a1ce0c7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6daa5a1ce0c7.txt

## Output excerpt

**INTERNAL REASONING (≈210 tokens)**  
Scanned the supplied file for public items, evidence‑tracking gaps, and panic sources. Visible code lacks any `pub fn` definitions, so the API table is limited to the public constants/structs that appear. No `unwrap!`, `expect!`, `panic!`, or `unreachable!` occur outside test cfg. Evidence‑related fields (`epistemic_status`, `governor_reason`) are set without shown provenance, indicating a potential verification‑without‑evidence risk. The weakest claim is the deterministic correction detector; we will stress‑test it in the re‑pass.

---

### 1. PUBLIC API TABLE  
| Item | Type | One‑line contract |
|------|------|-------------------|
| `CONTRACT_VERSION` | `pub const &str` | Exports the current API contract version (immutable). |
| `TurnRequest` | `pub struct` | Input for a turn: optional session id, utterance, persona/era/tone, optional clone params, optional explicit correction. |
| `CorrectionOf` | `pub struct` | Declares a user correction: claim identifier, old value, new value (old may be “unspecified”). |
| `CloneParams` | `pub struct` | Optional voice‑clone request: backend name, reference wav path, consent string (“owner:<ms>” or “licensed:<ref>”). |
| `CloneAudioView` | `pub struct` | Output of a successful clone: backend, sample rate, PCM16 sample count, base64‑encoded mono PCM16 audio. |
| `TurnResponse` | `pub struct` (partial) | Response containing request‑id, session‑id, reply text, epistemic status, response mode, governor reason, rejected fields, lite decision, latency, fixture flag, and provider selection. |

*(No `pub fn` definitions appear in the excerpt; they would be defined later in the file.)*

---

### 2. EVIDENCE VIOLATIONS  
| Location (approx. line) | Issue |
|--------------------------|-------|
| `TurnResponse::epistemic_status` (line ~115) | Can be set to `EpistemicStatus::Proven` without shown evidence receipt; no explicit `Receipt` or `ClaimRevision` is attached before this field is populated. |
| `TurnResponse::governor_reason` (line ~116) | May contain a verification claim (e.g., “validated”) that is not backed by an evidence path; the governor’s decision logic is not visible here. |
| `detect_correction` (line ~78) | Returns a `String` that is later used as `correction_of.new_value` without creating an evidence receipt; the correction is treated as proven without provenance. |

*(Line numbers are estimated from the snippet; adjust to actual file.)*

---

### 3. PANIC SURFACES  
| Location | Severity | Fix |
|----------|----------|-----|
| None found (no `unwrap`, `expect`, `panic!`, or `unreachable!` outside `#[cfg(test)]`). | – | – |

---

### 4. TOP 3 RISKS  
1. **Missing evidence binding for proven claims** – The API can return `epistemic_status: Proven` without anchoring the claim to a `Receipt`/`ClaimRevision`. *Remediation:* Before setting `EpistemicStatus::Proven`, instantiate a `Receipt` (or `ClaimRevision`) via `receipts::now_ms` and attach it to the response or sto
