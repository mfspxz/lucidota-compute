# Burn execution exec-3b8198fcd4bf

- ts: 2026-10-08T21:10:42Z
- lane: gemini
- task_id: task-fe8346cd3bd4
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: 91dfbd980455e5ce
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 12925
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3b8198fcd4bf"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3b8198fcd4bf.txt

## Output excerpt

```rust
//! Audit levels for proof‑ledger entries.
//!
//! The module implements a deterministic audit pipeline: the same ledger data
//! and audit mode always produce the same report.  Five audit modes are
//! available, controlled by the `audit::mode` flag:
//! - **integrity** – verifies JSON parsing, schema conformance, hash chain
//!   consistency, and canonical field presence.
//! - **semantics** – folds entries into claims, checks actor non‑empty,
//!   valid dimensions, immutable assertion ordering, orphan detection,
//!   and stale‑verification rules.
//! - **evidence** – ensures every asserted‐or‑better dimension has an
//!   associated probe contract when required by the protocol.
//! - **freshness** – validates that `observed_at` lies within 24h of
//!   `recorded_at` and rejects entries that exceed this window, preventing
//!   replay/duplicate attacks.  The `FRESHNESS_WINDOW_SECS` constant
//!   defines the window, and `CLOCK_SKEW_SECS` gives acceptable
