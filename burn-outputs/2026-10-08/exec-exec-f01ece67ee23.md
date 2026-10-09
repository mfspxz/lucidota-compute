# Burn execution exec-f01ece67ee23

- ts: 2026-10-08T21:05:19Z
- lane: gemini
- task_id: task-ba3b8f3e7e7c
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: 557cb5a78bcca9f2
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 9266
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f01ece67ee23"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f01ece67ee23.txt

## Output excerpt

```rust
//! # Audit Module
//!
//! This module validates ledger entries at various **audit levels**,
//! ensuring deterministic correctness for the same ledger state and audit mode.
//! It is a building block of the receipt‑envelope pipeline and is invoked
//! before appending an envelope to the ledger.
//!
//! ## Audit Levels (deterministic)
//! - **integrity**: Checks JSON validity, schema conformance,
//!   hash chain integrity, and canonical form.
//! - **semantics**: Verifies claim existence, no orphans,
//!   immutability, and valid dimensions/actors/timestamps.
//! - **evidence**: Ensures every ASSERTED‑or‑better dimension
//!   has an associated probe contract that the protocol requires.
//! - **freshness**: Requires `observed_at` to be within 24 h of
//!   `recorded_at` (`FRESHNESS_WINDOW_SECS`), rejects stale
//!   observations (closes RT‑2026‑10‑08‑STALE‑EXEC) and tolerates
//!   clock skew of up to 5 min (`CLOCK_S
