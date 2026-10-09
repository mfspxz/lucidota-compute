# Burn execution exec-5856b5ee88ba

- ts: 2026-10-08T21:15:03Z
- lane: gemini
- task_id: task-10128de28510
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: 3e9be330fdfdc301
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 13873
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5856b5ee88ba"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5856b5ee88ba.txt

## Output excerpt

```rust
//! # Audit module
//!
//! Provides deterministic verification stages for a proof‑ledger receipt.  
//! Each stage corresponds to a “level” that can be applied at any point in
//! the read‑verify‑append pipeline:
//! * **integrity** – verifies JSON schema, canonical byte order, hash chain,  
//!   and basic record layout.
//! * **semantics** – folds entries into a tree of claims, detects orphans,
//!   ensures immutable state transitions, and validates dimensions/actors.
//! * **evidence** – (not yet implemented in this file) would require a probe
//!   contract for every ASSERTED or better dimension.
//! * **
