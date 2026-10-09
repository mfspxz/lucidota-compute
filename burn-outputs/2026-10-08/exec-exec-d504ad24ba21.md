# Burn execution exec-d504ad24ba21

- ts: 2026-10-08T21:12:42Z
- lane: gemini
- task_id: task-14f952b21878
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: 659d1b1ce42e5aa2
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 6621
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d504ad24ba21"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d504ad24ba21.txt

## Output excerpt

```rust
//! # Audit module
//!
//! Provides deterministic, layered verification of a ledger’s
//! JSON records.  When the receipt‑envelope pipeline reads a batch of
//! entries, `audit` validates:
//
//! * **Integrity** – JSON parsing, schema conformance, hash‑chain,
//!   canonical form, required fields.
//! * **Semantics** – assertion/verification correctness, no orphan
//!   claims, dimension validity, immutable update rules,
//!   `actor` presence, timestamp sanity.
//! * **Evidence** – every asserted dimension has a corresponding
//!   probe contract (proven when the protocol requires one).
//! * **Freshness** – `observed_at` lies within a 24‑h window before
//!   `recorded_at`; rejects stale, replayed entries.
//! * **Reprobe** – re‑executes probes, binding the stdout digest to
//!   an actual run.
//!
//! The `Report` struct records failures, warnings, and the number of
//! entries checked.  It is pure data; all checks are pure functions
//! except for probe execution in the *reprobe* tier.
//!
//! Invariants:
//! * The audit result depends only on the ledger and the audit mode
//!   (same input → same report).  Guarantees deterministic playback.
//! * `FRESHNESS_WINDOW_SECS` and `CLOCK_SKEW_SECS` enforce temporal
//!   consistency to close the stale‑execution edge case.
//! * `integrity` and `semantics` rely on `ledger::verify_chain` and
//!   `model::fold` respectively, which already enforce logical
//!   constraints.
//!
//! The module is the final validation step before a receipt record is
//! accepted into the ledger, ensuring that every envelope is
//! cryptographically and semantically sound.```

