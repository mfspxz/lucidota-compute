# Burn execution exec-cb012b52416a

- ts: 2026-10-08T20:25:26Z
- lane: nvidia
- task_id: task-4b1d5cdc9e5a
- kind: cross_review (round 1)
- objective: cross-file contract agreement: audit.rs vs lib.rs
- task_class: reasoning value: 0.7
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 26a93ba305611657
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25821
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-cb012b52416a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-cb012b52416a.txt

## Output excerpt

**Reasoning (under 300 tokens)**  
- audit.rs defines a `Report` struct and public functions `integrity`, `semantics`, … that take `&[Map<String, Value>]` and mutate a `Report`. No `Result`/`Error` types are returned; errors are collected in `Report`.  
- lib.rs only re‑exports the sub‑modules (`audit`, `bundle`, …). It does **not** re‑export the audit functions themselves, nor does it define any error types or envelope contracts.  
- Therefore the public‑function contract exposed at the crate root differs: callers must use `crate::audit::integrity` instead of `crate::integrity`. The error‑handling style (Report vs. Result) is internal to the audit module and is not contradicted by lib.rs because lib.rs does not expose those functions.  
- Envelope assumption (`Vec<Map<String, Value>>`) is only documented in audit.rs; lib.rs does not conflict with it because it merely makes the modules available.

**Mismatches**

| File | Line(s) | Issue | Severity | Who should change |
|------|---------|-------|----------|-------------------|
| lib.rs | 2‑9 | Does not re‑export audit’s public functions (`integrity`, `semantics`, `evidence`, `freshness`, `reprobe`, `full`). Users cannot call them via the crate root. | Medium (API usability) | **lib.rs** – add `pub use audit::{integrity, semantics, evidence, freshness, reprobe, full};` (or similar). |
| lib.rs | 2‑9 | No explicit error‑type re‑export for audit functions (they use `Report`). Not a conflict, but if a caller expects `Result`, the mismatch is in audit’s design, not lib.rs. | Low (design choice) | No change needed; audit’s contract is intentional. |
| audit.rs | 28‑74 | Assumes `entries: &[Map<String, Value>]` (envelope). lib.rs does not document this assumption, but the assumption is internal to the audit module and is not violated by lib.rs. | None (internal) | No change needed. |

**Evidence of agreement**  
- Both files are in the same crate; audit.rs imports `ledger`, `model`, `time` via `crate::…`, which lib.rs also re‑exports, showing they share the same underlying modules.  
- No contradictory type signatures or error definitions appear between the two files; the only divergence is the missing re‑export in lib.rs.  

**Adversarial re‑pass (focus on weakest claim)**  
The weakest claim is that “lib.rs does not conflict with audit’s envelope assumption.” To test it, imagine a downstream crate that only imports `crate::integrity` (expecting it at the root) and passes a `Vec<Map<String, Value>>` that lacks the `"kind"` key. If lib.rs fails to re‑export `integrity`, the downstream crate cannot call the function at all, leading to a compile‑time error—not a runtime mismatch. Thus the envelope assumption remains unchallenged; the real risk is the missing re‑export, which we flagged above. No further inconsistency is found.
