# Burn execution exec-c896e4a0e17d

- ts: 2026-10-08T21:07:33Z
- lane: gemini
- task_id: task-12a8104ca250
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: 27352c8828e4c68c
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 12091
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c896e4a0e17d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c896e4a0e17d.txt

## Output excerpt

```rust
//! Audit module
//!
//! This module implements deterministic integrity checks for the
//! `proof‑ledger`.  A receipt‑envelope advertises a sequence of JSON
//! entries that must satisfy a quadruple of properties that can be
//! selectively enabled when performing
