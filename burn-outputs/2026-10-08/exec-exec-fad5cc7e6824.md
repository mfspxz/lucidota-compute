# Burn execution exec-fad5cc7e6824

- ts: 2026-10-08T21:09:16Z
- lane: gemini
- task_id: task-5a2dfecd25b1
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: 8f88b29226156a36
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 15126
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fad5cc7e6824"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fad5cc7e6824.txt

## Output excerpt

```rust
//! # Audit module
//!
//! Handles deterministic audit of ledger entries before they are added to the
//! blockchain.  A *receipt envelope* consists of JSON entries that must be
//! canonical, hashed, timestamped and causally linked.  This module exposes
//! six audit levels that progressively validate those properties:
//!
//! - **integrity** – checks the hash chain, required fields and canonical form.
//! - **semantics** – folds entries into a claim set, ensuring no orphans,
//!   immutable claims and valid dimensions, actors and timestamps.
//! - **evidence** – verifies that every asserted or proven dimension has a
//!   corresponding, protocol‑required probe contract.
//! - **freshness** – enforces a 24‑hour window between `observed_at` and
//!   `recorded_at` and guards against replays or duplicates.
//! - **reprobe** – re‑executes verification probes and binds the resulting
//!   stdout digest to a real probe run.
//! - **full** – a combination of the above (integrity + semantics +
//!   evidence + freshness).
//!
//! The `Report` struct aggregates failures, warnings and the number of checked
//! entries, allowing callers to decide whether to abort or continue.  Armed
//! with `FRESHNESS_WINDOW_SECS` and `CLOCK_SKEW_SECS`,
