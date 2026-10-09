# Burn execution exec-621f7ff9435c

- ts: 2026-10-08T21:13:54Z
- lane: gemini
- task_id: task-0905521af9d5
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: e84e0b7263f7724d
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 19136
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-621f7ff9435c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-621f7ff9435c.txt

## Output excerpt

```rust
//! # Audit Module
//!
//! The `audit` module implements deterministic validation for incoming
//! ledger entries.  Audits are deterministic: the same ledger and audit
//! mode always produce the same `Report`.  It exposes five audit levels,
//! each adding stop‑gap checks on top of the basic ledger verification:
//! * `integrity` – JSON parsing, schema conformance, hash chain and
//!   canonical‑form consistency.  
//! * `semantics` – fold‑style validation of the claim lifecycles,
//!   dimension sanity, actor presence and orphan detection.  
//! * `evidence` – for each supplied dimension, probes are
//!   executed to confirm the contract’s existence where the protocol
//!   mandates it.  
//! * `freshness` – ensures that `observed_at` timestamps lie within
//!   a 24h window before `recorded_at` and that no replay/duplicate
//!   detections are present.  The window plus the 5s clock‑skew
//!   tolerance are constants exposed as `FRESHNESS_WINDOW_SECS` and
//!
