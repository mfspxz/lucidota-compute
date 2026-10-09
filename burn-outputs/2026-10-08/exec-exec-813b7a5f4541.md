# Burn execution exec-813b7a5f4541

- ts: 2026-10-08T20:52:49Z
- lane: gemini
- task_id: task-05252940294e
- kind: module_docs (round 0)
- objective: write module-level //! docs for model.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: c69c2cbd98246238
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 10232
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-813b7a5f4541"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-813b7a5f4541.txt

## Output excerpt

```rust
//! Claim state machine governing the LUCIDOTA proof‑ledger.
//! Entries are parsed from the receipt‑envelope stream and folded into immutable `Claim`
//! records which track three validation dimensions: `implemented`, `deployed`, `proven`.
//! Each dimension progresses deterministically: `UNKNOWN ➜ ASSERTED ➜ VERIFIED|FAILED`.
//! No UNKNOWN → VERIFIED transition is permitted; a verification event is required.
//! Claims are append‑once: a duplicate `id` with identical or altered text is rejected
//! as a replay or foreign insert, guaranteeing claim identity immutability.
//! Assertions mutate only the target dimension from `UNKNOWN` to `ASSERTED`, never
//! overriding `VERIFIED` or `FAILED` states.
//! A claim’s overall status is derived from its dimensions: all verified → `SHIPPED`,
//! any failed → `BROKEN`, otherwise `NOT SHIPPED`.
//! The `fold` function consumes a slice of JSON maps (ledger entries) and enforces
//! invariants: no orphan evidence, valid dimensions, and the correct state path.
//! It constructs a sorted `BTreeMap` of claims, where each claim maintains a
//! history of its last verification event for evidence display.
//! The module never rewrites history, preserving the audit trail required by the
//! LUCIDOTA security model.
//! `Claim` and `DimState` expose straightforward string representations for
//! serialization and user reporting.
//! The functions are pure and error‑propagating via `Result`, suitable for the
//! transactional processing pipeline of the proof‑ledger.
//! A dimension can never regress: once `VERIFIED` or `FAILED`, subsequent
//!
