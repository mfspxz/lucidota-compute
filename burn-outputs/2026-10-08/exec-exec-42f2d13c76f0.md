# Burn execution exec-42f2d13c76f0

- ts: 2026-10-08T21:11:25Z
- lane: gemini
- task_id: task-7b295c38c244
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: 2a7dbb9f45818cf0
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 10974
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-42f2d13c76f0"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-42f2d13c76f0.txt

## Output excerpt

```rust
//! # Audit module
//!
//! This module implements the audit pipeline for receipt‑envelopes in the
//! Proof‑Ledger.  It validates a *batch* of ledger entries (`Map<String,
//! Value>`) against five deterministic audit levels:
//! 1. **Integrity** – JSON validity, schema, hash chain, canonicality.
//! 2. **Semantics** – no orphans, immutable claims, valid dimensions and
//!    actors, timestamp ordering, and claim life‑cycle tracking.
//! 3. **Evidence** – each asserted or better dimension must have a probing
//!    contract (if required by the protocol).
//! 4. **Freshness** – `observed_at` must be within `FRESHNESS_WINDOW_SECS`
//!    of `recorded_at` and not too far in the future (`CLOCK_SKEW_SECS`).
//! 5. **Reprobe** – re‑run verification probes and bind `stdout_digest` to a
//!    real probe execution.
//!
//
