# Burn execution exec-a2e55ed265d7

- ts: 2026-10-08T21:02:49Z
- lane: gemini
- task_id: task-536021642ea4
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: db917aecbf5b64a5
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 13437
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a2e55ed265d7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a2e55ed265d7.txt

## Output excerpt

//! Audit module for the proof‑ledger.
//!
//! *Defines deterministic audit levels* that guarantee the same ledger
//! and audit mode always produce identical results.
//!
//! Audit levels (default is `full`):
//! - **integrity** – JSON validity, schema, hash chain, canonical form;
//! - **semantics** – existence of claims, no orphans, immutability,
//!   valid dimensions/actors/timestamps;
//! - **evidence** – every asserted (or better) dimension has a required
//!   probe contract; only proofs that satisfy the protocol are accepted;
//! - **freshness** – `observed_at` must be within 24h of `recorded_at`,
//!   preventing replay of stale data;
//! - **reprobe** – re‑execute verification probes and capture their
//!   `stdout_digest`;
//! - **full** – `integrity` + `semantics` + `evidence` + `freshness`.
//!
//! The module exposes:
//! - `FRESHNESS_WINDOW_SECS` and `CLOCK_SKEW_SECS` for time tolerances;
//! - `Report` holds failures, warnings and a count of checked entries;
//! - `integrity`, `semantics`, `evidence`, `freshness`, `reprobe` functions
//!   that mutate a `Report`.
//!
//! Invariants:
//! - All checks are deterministic over the same entry set and audit mode;
//! - The hash chain is verified via `ledger::verify_chain`;
//! - Semantic folds eliminate orphans and enforce immutability;
//
