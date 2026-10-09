# Burn execution exec-9dd8541b2027

- ts: 2026-10-08T21:12:03Z
- lane: gemini
- task_id: task-2466679f9bd9
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: fd94d7b62ac37f4d
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 12006
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9dd8541b2027"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9dd8541b2027.txt

## Output excerpt

```rust
//! # Audit Module
//!
//! The `audit` module implements deterministic receipt verification primitives
//! that are used by the receipt‑envelope pipeline of the Proof‑Ledger.
//!
//! It offers six audit levels:
//! * **`integrity`** – verifies JSON structure, canonical fields, and the hash chain.
//! * **`semantics`** – folds claims into a consistency graph, checks actor/state
//!   validity, and guards against
