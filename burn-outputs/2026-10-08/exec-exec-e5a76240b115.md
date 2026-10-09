# Burn execution exec-e5a76240b115

- ts: 2026-10-08T21:13:14Z
- lane: gemini
- task_id: task-72fc3f55e85a
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: c11d9eca41cb740d
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 16355
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e5a76240b115"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e5a76240b115.txt

## Output excerpt

```rust
//! # Audit Module
//!
//! The audit API validates receipts read from the ledger against a
//! multi‑level invariant stack, facilitating a **deterministic** vault
//! that maps a given ledger slice and audit mode to the same outcome.
//!
//! The public façade exposes two entrypoints: `integrity` and `semantics`,
//! each accepting an opaque JSON slice (`&[Map<String, Value>>`) and a mutable
//! `Report` accumulating failures and warnings.  Calls are idempotent – the
//! same input produce the same `Report` regardless of timing or caller.
//!
//! Audit levels (with brief description):
//! - **integrity** – verifies JSON validity, schema, chain hash, and
//!   canonical layout.
//! - **semantics** – folds all entries into a claim
