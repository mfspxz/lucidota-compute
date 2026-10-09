# Burn execution exec-83da8ad904c0

- ts: 2026-10-08T21:12:15Z
- lane: gemini
- task_id: task-8b0dee0c7584
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: 8915000b9b7d1975
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 8076
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-83da8ad904c0"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-83da8ad904c0.txt

## Output excerpt

```rust
//! # Audit Module
//! 
//! This module validates a batch of ledger entries that have already
//! passed JSON parsing and schema verification.  Its job is to
//! confirm that the *ledger invariant* holds for the receipt‑envelope
//! pipeline and to surface any semantic anomalies before the entries
//! are persisted.
//! 
//! ## Core Auditing Levels
//! - **Integrity** – checks the hash chain, required fields,
//!   and that `hash` matches the canonical byte representation.
//! - **Semantics** – folds entries into in‑memory claims,
//!   verifies actors, dimensions, and ensures immutability of
//!   previously asserted values.
//! - **Evidence** – makes sure every declared “probed” dimension
//!   has an accompanying contract.
//! - **Freshness** – enforces the `FRESHNESS_WINDOW_SECS` policy
//!   and tolerates nominal `CLOCK_SKEW_SECS`.
//! - **Re‑probe** – re‑executes probes to bind the observed
//!
