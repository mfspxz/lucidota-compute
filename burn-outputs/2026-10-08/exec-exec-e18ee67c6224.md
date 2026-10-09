# Burn execution exec-e18ee67c6224

- ts: 2026-10-08T21:04:44Z
- lane: gemini
- task_id: task-951846ce34ae
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: 34d8fe114bbe6907
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 13640
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e18ee67c6224"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e18ee67c6224.txt

## Output excerpt

```rust
//! Audit utilities for the proof‑ledger.  
//!  
//! The module exposes five audit levels – *integrity*, *semantics*, *evidence*,
//! *freshness*, and *reprobe* – each representing a deterministic pass that
//! can be applied to any ledger segment during the receipt‑envelope
//! verification pipeline.  
//!  
//! ## Invariants  
//! * Every audit operates on an already‑validated JSON entry slice.  
//! * `Report` collects failures, warnings, and how many entries were examined.  
//! * `FRESHNESS_WINDOW_SECS` and `CLOCK_SKEW_SECS` form the heartbeat guarantees:
//!   * `observed_at` must be within 24 h before its `recorded_at`
//!   * not in the future beyond 5 
