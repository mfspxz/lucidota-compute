# Burn execution exec-1a1a4c2c2450

- ts: 2026-10-08T21:14:39Z
- lane: gemini
- task_id: task-d41d7262c94b
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: 6fd30c2d2cfa1082
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 13186
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1a1a4c2c2450"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1a1a4c2c2450.txt

## Output excerpt

```rust
//! # Audit
//!
//! This module implements deterministic audit checks for the receipt‑envelope
//! processing pipeline in the Proof‑Ledger.
//!
//! ## Audit levels
//! - **integrity** – validates JSON, schema, hash chain and canonical form.  
//! - **semantics** – ensures well‑formed claims, no orphans, immutable
//!   updates, and dimensional correctness.  
//! - **evidence** – verifies that every assertion (or stronger) dimension
//!   has an associated probe contract when the protocol demands it.
//! - **freshness** – checks that `observed_at` lies within 24 h of
//!   `recorded_at` and is no more than 5 min into the future.  
//! - **reprobe** – re‑executes verification probes, binding
//!   `stdout_digest` to a fresh probe run.  
//! - **full** – the composite of the above levels.
//!
//! The module exposes a `Report` struct that aggregates failures,
//! warnings, and processed entries. Each audit function receives a slice of
//! JSON entries and mutates a `Report`, incrementing `checked` for every
//! processed record.
//!
//! **Invariants
