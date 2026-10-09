# Burn execution exec-099b670cb528

- ts: 2026-10-08T20:25:07Z
- lane: nvidia
- task_id: task-d8bd706ee19f
- kind: audit_rs (round 1)
- objective: audit indy-reads receipts.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f596edb2d68a0b7e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19710
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-099b670cb528"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-099b670cb528.txt

## Output excerpt

**Internal reasoning (≈120 tokens)**  
Scanned the file for public items, evidence‑tracking gaps, unwraps, and high‑impact flaws. Noted missing evidence‑ID setters, non‑deterministic receipt IDs, and possible misuse of ClaimRevision fields. No runtime panics outside tests.

---

### 1. PUBLIC API TABLE  

| Item | Kind | Contract (inputs → outputs, invariants) |
|------|------|------------------------------------------|
| `Receipt` | struct | Holds a hash‑chained record; fields are set by `ReceiptBuilder`. |
| `ClaimRevision` | struct | Immutable record of a user‑driven claim correction; `source` = "USER", `previous_output` = "INVALIDATED". |
| `ReceiptBuilder` | struct | Fluently builds a `Receipt`; starts with random `receipt_id` and current timestamp. |
| `hash_str(s: &str) -> String` | fn | Returns hex‑encoded SHA‑256 of `s`; deterministic, collision‑resistant. |
| `now_ms() -> u64` | fn | Returns milliseconds since UNIX epoch; defaults to 0 on clock error. |
| `ReceiptBuilder::new(req_id, sess_id, actor, op)` | fn | Creates builder; sets `request_id`, `session_id`, `actor`, `operation`; other fields empty/default. |
| `.input(s)` | fn | Sets `input_hash = hash_str(s)`; returns self. |
| `.decision(d)` | fn | Sets `decision = d.into()`; returns self. |
| `.epistemic(e)` | fn | Sets `epistemic_status = Some(e.into())`; returns self. |
| `.model(m)` | fn | Sets `model = Some(m.into())`; returns self. |
| `.output(s)` | fn | Sets `output_hash = hash_str(s)`; returns self. |
| `.duration_ms(ms)` | fn | Sets `duration_ms = ms`; returns self. |
| `.success(ok)` | fn | Sets `success = ok`; returns self. |
| `.prev_hash(h)` | fn | Sets `prev_hash = h.to_string()`; returns self. |
| `.revision(r)` | fn | Sets `revision = Some(r)` (only meaningful for operation `"claim.revise"`); returns self. |
| `.build()` | fn | Consumes builder, returns the populated `Receipt`. |
| `ClaimRevision::new(claim, old, new, interrupted)` | fn | Returns `ClaimRevision` with hard‑coded `source="USER"`, `previous_output="INVALIDATED"`; fields copied from args. |

---

### 2. EVIDENCE VIOLATIONS  

A receipt can claim success or a verified decision while `evidence_ids` remains empty – no builder method populates this field.

- **Line 71**: `pub fn success(mut self, ok: bool) -> Self` – sets `success` without requiring evidence.  
- **Line 58**: `pub fn decision(mut self, d: impl Into<String>) -> Self` – records a decision (e.g., “QUALIFIED”) without evidence.  
- **Line 84**: `pub fn build(self) -> Receipt` – finalizes a receipt that may have `success == true` and a non‑trivial `decision` while `evidence_ids` is still the default empty vector (initialized line 31).  

Thus, a receipt can be marked PROVEN/verified with no evidential trail.

---

### 3. PANIC SURFACES  

No `unwrap`, `expect`, `panic!`, or `unreachable!` appear outside `#[cfg(test)]`. The only fallible call (`SystemTime::now().duration_since`) is safely handled with `unwrap_or(0)`. **Severity: none**.

---

##
