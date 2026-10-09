# Burn execution exec-2d4ee07c5949

- ts: 2026-10-08T21:03:51Z
- lane: gemini
- task_id: task-e5276e727af4
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: 99f628640cccebd3
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 12015
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2d4ee07c5949"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2d4ee07c5949.txt

## Output excerpt

```rust
//! Audit module
//! ====================
//! The *audit.rs* module implements a deterministic, multi‑layer
//! validation pipeline for the proof‑ledger.  It exposes a set of
//! audit functions (`integrity`, `semantics`, `evidence`, `freshness`,
!//! `reprobe`, and `full`) and a simple `Report` struct that aggregates
//! //! failures and warnings.  The module is invoked by the
//! //! *receipt‑envelope* pipeline just before a ledger amendment is
//! //! persisted;  each audit level corresponds to a distinct set of
//! //! invariants that, together, guarantee correctness, freshness and
//! //! honesty of the ledger state.
//! 
//! # Audit Levels
//! * `integrity`  – checks JSON validity, schema conformance, and hash
//!   chain consistency.  Failure indicates a corrupted or tampered
//!   transaction chain.
//! * `semantics` – folds the entry stream to enforce orphan removal,
//!   immutable state, and valid dimension/actor relationships.
//! * `evidence`  – verifies that every asserted
