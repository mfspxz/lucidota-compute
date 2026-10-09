# Burn execution exec-1d555c041c08

- ts: 2026-10-08T21:12:57Z
- lane: gemini
- task_id: task-7fb9cdf004a4
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: 56456a10e06fe5cd
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 11652
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1d555c041c08"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1d555c041c08.txt

## Output excerpt

```rust
//! Audit module
//!
//! This module implements the audit pipeline that validates ledger entries
//! before they are appended.  It exposes three public functions:
//!
//! * `integrity` – verifies the JSON schema, canonical form and hash chain.
//! * `semantics` – folds entries into claims, checks actor/non‑empty and
//!   dimension consistency, and detects life‑cycle violations.
//! * `evidence` – (not shown in the snippet) would ensure each
//!   ASSERTED‑or‑better dimension has an associated *probe* contract.
//! * `freshness` – (not shown) checks that `observed_at` lies within the
//!   `FRESHNESS_WINDOW_SECS` of `recorded_at` and is not too far in the
//!   future (`CLOCK_SKEW_SECS`).
//!
//! The public `Report` aggregates failures, warnings and the number of
//! processed entries, providing a deterministic audit trail – the same
//! ledger + mode yields the same report.
//!
//! Invariants:
//! * Every chain segment has a valid `prev_hash` and `hash` pair; any
//!   deviation is a fatal integrity failure.
//! * Dates are treated in UTC; the module does not correct timestamps but
//!   flags future skew beyond `CLOCK_SKEW_SECS`.
//! * Actor strings must be non‑empty; missing or blank actors cause a
//!   semantics failure.
//! * Claim updates must respect immutability (no later assertions can
//!   retro‑actively overturn an earlier valid assertion).
//!
//! The audit functions are used by the receipt‑envelope pipeline to
//! *demonstrate* that every append is valid before it is persisted.
//! They are deliberately *deterministic* – no randomization, so audit
//! results are replayable and machine‑verifiable.  The module deliberately
//! does **not** perform network I/O or side‑effectful probing; those
//! responsibilities belong
