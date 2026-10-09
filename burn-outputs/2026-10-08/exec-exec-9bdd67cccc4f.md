# Burn execution exec-9bdd67cccc4f

- ts: 2026-10-08T21:04:06Z
- lane: gemini
- task_id: task-4c3426046adc
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: b525dd1a574acd56
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 13068
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9bdd67cccc4f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9bdd67cccc4f.txt

## Output excerpt

```rust
//! `audit` module provides deterministic audit flows for the Proof‑Ledger.
//!
//! ## Weight levels
//! - `integrity`: JSON validity, canonical hash chain, field presence.  
//! - `semantics`: claim existence, no orphans, immutable dimensions, valid
//!   actors/timestamps, basic lifecycle checks.  
//! - `evidence`: every ASSERTED‑or‑better dimension must satisfy a
//!   verified probe contract.  
//! - `freshness`: `observed_at` must lie within `FRESHNESS_WINDOW_SECS` of
