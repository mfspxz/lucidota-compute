# Burn execution exec-fc4843585f70

- ts: 2026-10-08T20:47:49Z
- lane: nvidia
- task_id: task-db8300e8f48a
- kind: audit_rs (round 8)
- objective: audit indy-reads receipts.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 956c3e6de78ec1eb
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23584
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fc4843585f70"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fc4843585f70.txt

## Output excerpt

**PUBLIC API TABLE**

| Item | Contract (inputs → outputs, invariants) |
|------|------------------------------------------|
| `pub struct Receipt` | Data container; fields are set by `ReceiptBuilder`. No invariants enforced at construction. |
| `pub struct ClaimRevision` | Holds a user‑initiated claim correction. Invariants: `source == "USER"` and `previous_output == "INVALIDATED"` (enforced only by `ClaimRevision::new`). |
| `pub fn hash_str(s: &str) -> String` | Returns SHA‑256 hex digest of `s`. Deterministic, pure. |
| `pub fn now_ms() -> u64` | Returns milliseconds since UNIX epoch; falls back to `0` on clock error. |
| `pub struct ReceiptBuilder` | Builder state; holds a mutable `Receipt`. |
| `impl ReceiptBuilder::new(request_id, session_id, actor, operation) -> Self` | Creates builder with fresh UUID `receipt_id`, current timestamp, empty hashes, default fields (`success = false`, `revision = None`). |
| `pub fn input(self, s: &str) -> Self` | Sets `receipt.input_hash = hash_str(s)`. |
| `pub fn decision(self, d: impl Into<String>) -> Self` | Sets `receipt.decision = d.into()`. |
| `pub fn epistemic(self, e: impl Into<String>) -> Self` | Sets `receipt.epistemic_status = Some(e.into())`. |
| `pub fn model(self, m: impl Into<String>) -> Self` | Sets `receipt.model = Some(m.into())`. |
| `pub fn output(self, s: &str) -> Self` | Sets `receipt.output_hash = hash_str(s)`. |
| `pub fn duration_ms(self, ms: u64) -> Self` | Sets `receipt.duration_ms = ms`. |
| `pub fn success(self, ok: bool) -> Self` | Sets `receipt.success = ok`. |
| `pub fn prev_hash(self, h: &str) -> Self` | Sets `receipt.prev_hash = h.to_string()`. |
| `pub fn revision(self, r: ClaimRevision) -> Self` | Sets `receipt.revision = Some(r)`. |
| `pub fn build(self) -> Receipt` | Consumes builder and returns the populated `Receipt`. |
| `impl ClaimRevision::new(claim, old_value, new_value, speech_interrupted) -> Self` | Returns `ClaimRevision` with fields copied, `source = "USER"`, `previous_output = "INVALIDATED"`. |

---

**EVIDENCE VIOLATIONS**

- **Line 71** (`pub fn success(self, ok: bool) -> Self`) – `success` can be set to `true` without ever populating `receipt.evidence_ids`. No method exists to add evidence, so a receipt may claim PROVEN status with zero evidence.  
- **Lines 92‑94** (test `test_receipt_created_for_decision`) and **line 101** (test `test_receipt_contains_request_id`) – both set `success(true)` while leaving `evidence_ids` empty, demonstrating the missing evidence path.  
- **No method** to push into `evidence_ids` anywhere in the file; the field is permanently empty for all receipts.

---

**PANIC SURFACES**

- *None.* All fallible calls (`duration_since`, `Uuid::new_v4`, `hex::encode`) are handled with `unwrap_or` or produce `String`; no `unwrap`, `expect`, `panic!`, or `unreachable!` appears outside `#[cfg(test)]`.

---

**TOP 3 RISKS & REMEDIATIONS**

| # | Risk | Concrete Remediation |
|---|------|----------------------|
| 1 | **Missing evidence track
