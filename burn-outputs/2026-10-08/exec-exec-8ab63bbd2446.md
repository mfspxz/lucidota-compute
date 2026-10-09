# Burn execution exec-8ab63bbd2446

- ts: 2026-10-08T21:12:34Z
- lane: gemini
- task_id: task-d403766670ae
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: 224d13f514031d71
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 7266
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8ab63bbd2446"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8ab63bbd2446.txt

## Output excerpt

```rust
//! Audit subsystem for the LUCIDOTA proof‑ledger.
//!
//! The module implements a deterministic, multi‑tier audit pipeline that can
//! be invoked on a batch of Ledger entries (the JSON receipt‑envelopes).
//! Each entry is a canonical `serde_json::Map<String, Value>` that has already
//! passed JSON parsing, schema validation, and the hash chain check performed
//! by `ledger::read_strict`.
//!
//! The audit is split into levels:
//! * `integrity`: verifies the hash chain, presence of mandatory fields,
//!   and that the chain byte‑wise matches the stored hash (this is the
//!   only place canonical byte‑level validation happens in
