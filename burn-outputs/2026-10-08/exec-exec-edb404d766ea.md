# Burn execution exec-edb404d766ea

- ts: 2026-10-08T21:10:59Z
- lane: gemini
- task_id: task-a3aa438577bb
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: 07b80a7921bef0a2
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 6508
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-edb404d766ea"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-edb404d766ea.txt

## Output excerpt

```rust
//! # Audit Module
//!
//! Offers five deterministic audit levels for ledger entries:
//! - **integrity** – verify chain hashes and required fields;
//! - **semantics** – check claim validity, lifecycles, and non‑mutability;
//! - **evidence** – ensure every asserted dimension has an accompanying probe;
//! - **freshness** – reject observations older than 24 h or with excessive clock skew;
//! - **reprobe** – run full verification again comparing sigmas.
//!
//! The module defines:
//! * `FRESHNESS_WINDOW_SECS` and `CLOCK_SKEW_SECS` for time‑based checks;
//! * `Report` to collect failures
