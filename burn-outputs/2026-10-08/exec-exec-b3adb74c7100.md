# Burn execution exec-b3adb74c7100

- ts: 2026-10-08T21:01:51Z
- lane: gemini
- task_id: task-f35a829d59d2
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: 68a0fd7e476f9e1b
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 15280
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b3adb74c7100"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b3adb74c7100.txt

## Output excerpt

```rust
//! # Audit
//!
//! The audit module provides deterministic verification stages for a *receipt‑envelope*
//! collection (`Vec<Map<String, Value>>`).  A `Report` records pass/fail status along
//! with any diagnostics.  The module is split into five progressively
//! comprehensive auditing levels, selectable by the caller:
//!
//! * **integrity** – JSON validity, canonical form, and hash‑chain integrity.
//! * **semantics** – ensures every claim is well‑formed, no orphans,
//!   dimensionality constraints, and no state mutations that violate immutability.
//! * **evidence** – verifies that every asserted (or better) dimension has
//!   an appropriate probe contract present.
//! * **freshness** – checks `observed_at` lies within the 24‑hour `FRESHNESS_WINDOW_SECS`
//!   of `recorded_at`, and that clocks are not wildly skewed (`CLOCK_SKEW_SECS`).
//! * **reprobe** – re‑executes all verification probes and binds the computed
//!   stdout digest to the actual
