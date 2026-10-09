# Burn execution exec-bdb50e694f5e

- ts: 2026-10-08T20:59:41Z
- lane: gemini
- task_id: task-243c48c89fe4
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: 9a8355c8f64a2772
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 9374
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-bdb50e694f5e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-bdb50e694f5e.txt

## Output excerpt

```rust
//! # Audit Module
//!
//! The `audit` crate contains deterministic checks that run after a ledger entry is
//! appended but before the envelope is sealed.  It splits the work into **levels**,
//! each of which can be enabled or omitted depending on the desired granularity.
//! 
//! * **Integrity** – verifies JSON parsing, the schema, canonical form, and the
//!   cryptographic hash chain (`ledger::verify_chain`).  Any missing keys or
//!   mismatched hashes are fatal.
//! * **Semantics** – folds the entries into claims, ensuring no orphans,
//!   immutability of already‑verified dimensions, and that every dimension
//!   contains a known, non‑empty actor tag.  Failed folds are recorded in the
//!   report.
//! * **Evidence** – every ASSERTED-or-better dimension must have a corresponding
//!   probe contract; missing evidence is a warning but does not abort the write.
//! * **Freshness** – `observed_at` must be within 24 h of `recorded_at` and
//!   cannot be in the future more than 5 min.  Stale observations trigger a
//!   reprobe instead of replaying (closes RT‑2026‑10‑08‑STALE‑EXEC).
//! * **Reprobe** – re‑executes all verification probes and binds the actual
//!   digest to the envelope, then runs the freshness check again.
//! *
