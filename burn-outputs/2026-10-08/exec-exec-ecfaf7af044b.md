# Burn execution exec-ecfaf7af044b

- ts: 2026-10-08T21:15:17Z
- lane: gemini
- task_id: task-b19900779f0b
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: 844b824828bf0e4f
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 12919
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ecfaf7af044b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ecfaf7af044b.txt

## Output excerpt

```rust
//! # Audit Module
//!
//! The audit module checks deterministic properties of a ledger.
//! For a given ledger and audit mode, the same set of entries will
//! always yield the same `Report`.  It covers five levels:
//! * **integrity** – JSON
