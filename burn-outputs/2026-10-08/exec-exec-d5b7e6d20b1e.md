# Burn execution exec-d5b7e6d20b1e

- ts: 2026-10-08T20:51:21Z
- lane: gemini
- task_id: task-f24826d67454
- kind: module_docs (round 0)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: e947e85e49b00afe
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 12118
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d5b7e6d20b1e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d5b7e6d20b1e.txt

## Output excerpt

```rust
//! # Audit Module
//!
//! Handles deterministic verification of ledger entries.  An audit is a
//! *pure* computation: the same ledger and audit level always produce the
//! same `Report`.  It is used by the receipt‑envelope pipeline to decide
//! whether to accept, warn about, or reject a JSON receipt.
//!
//! ## Levels
//! * `--integrity` – JSON validity, schema, hash chain, canonical form.  
//! * `--semantics` – Claims exist, no orphans, immutable claims, valid dimensions,
//!   actors, and timestamps.  
//! * `--evidence` – Each asserted dimension must have a required probe in the
//!   contract.  
//! * `--freshness` – `observed_at` within `FRESHNESS_WINDOW_SECS` of
//!   `recorded_at`; rejects stale appends.  
//! * `--reprobe` – Re‑execute probes of all checked claims.  
//! * `--full` – Combination of `integrity`, `semantics`, `evidence`, and
//!   `freshness`.
//!
//! ## Constants
//! * `FRESHNESS_WINDOW_SECS` – 24‑hour window for `observed_at`.  
//! * `CLOCK_SKEW_SECS` – Allowed future offset for timestamps.
//!
//! ## `Report`
//! Accumulates `failures`, `warnings`, and a count of checked claims.  Callers
//! inspect `ok()` to determine audit success and use `failures`/`warnings` for
//! diagnostics.
//!
//! The module expects `entries: &[Map<String, Value>]` in the canonical JSON
//! form that the envelope already parses and canonicalises.  It relies on
//! `ledger::verify_chain`, `model::fold`, and `model::DIMS` for the low‑level
//! checks.  The audit logic is intentionally side‑effect‑free and
//! serialised‑input‑stable.
```
