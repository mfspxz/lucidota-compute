# Burn execution exec-43ebea51a38c

- ts: 2026-10-08T20:41:18Z
- lane: nvidia
- task_id: task-4f2c897e01fc
- kind: cross_review (round 6)
- objective: cross-file contract agreement: audit.rs vs lib.rs
- task_class: reasoning value: 0.7
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9b840d40291ec8c6
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 9296
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-43ebea51a38c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-43ebea51a38c.txt

## Output excerpt

**Agreement**

- **Error types:** Neither `audit.rs` nor `lib.rs` defines any custom error types or returns `Result` from its functions. Both rely solely on the `Report` struct to collect failures/warnings, so there is no mismatch in error‑type contracts.

- **Envelope assumptions:** `audit.rs` expects ledger entries as `&[Map<String, Value>]` (i.e., a slice of JSON objects) and accesses specific keys (`kind`, `schema`, `prev_hash`, `hash`, `recorded_at`, `actor`, `state`, etc.). `lib.rs` does not introduce any alternative envelope definition; it merely re‑exports the `audit` module (and other modules) for external consumers. Consequently, any external tooling that uses `lib.rs` will inherit the same envelope assumptions from `audit::integrity` / `audit::semantics`. No contradiction exists.

- **Public‑function contracts:** The functions `integrity`, `semantics`, `evidence`, `freshness`, `reprobe`, and `full` (implied by the comments) are **not** marked `pub` in `audit.rs`, making them private to the crate. `lib.rs` re‑exports the `audit` module but does not change the visibility of those functions; they remain inaccessible outside the crate unless the caller uses the module path (`crate::audit::…`). Since `lib.rs` does not declare any additional public functions or alter signatures, the public‑function contract presented by the library is exactly the set of items that are `pub` in `audit.rs` (none of the audit functions are). Thus there is no mismatch.

**Evidence of agreement**

- `audit.rs` contains no `use std::result;` or `type Result = …` definitions; all functions return `()` and mutate a `Report`.
- `lib.rs` consists solely of `pub mod …` statements; it adds no new types, traits, or function signatures.
- Both files reference the same external crates (`serde_json`, `crate::ledger`, `crate::model`, `crate::time`) and operate on the same `Map<String, Value>` entry type.

**Conclusion:** The error types, envelope assumptions, and public‑function contracts of `audit.rs` and `lib.rs` are fully consistent; no mismatches exist. No changes are required on either side.
