# Burn execution exec-74b289ea3608

- ts: 2026-10-08T21:16:24Z
- lane: gemini
- task_id: task-50690ee47136
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: 4135bc4a3f8d8d45
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 23460
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-74b289ea3608"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-74b289ea3608.txt

## Output excerpt

```rust
//! # Audit subsystem
//!
//! The *audit* module implements a deterministic cascade of checks that
//! run on ledger entries once a receipt envelope has been parsed and
//! the raw-append has been accepted. A `Report` collects failures and
//! warnings, enabling callers to assert the ledger’s quality level.
//!
//! ## Audit levels
//! * **integrity** – JSON validity, schema, hash‑chain and canonical form.  
//! * **semantics** – existence of claims, no orphan or mutated entries,
//!   valid dimensions, actors and timestamps.  
//! * **evidence** – every asserted or better dimension must have a probe
//!   contract where required.  
//! * **freshness** – `observed_at` must fall within `FRESHNESS_WINDOW_SECS` of
//!   `recorded_at` and respect `CLOCK_SKEW_SECS`.  
//! * **reprobe** – re‑execute all verification probes and bind their
//!   `stdout_digest` to the actual run.  

