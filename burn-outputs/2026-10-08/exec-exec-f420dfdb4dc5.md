# Burn execution exec-f420dfdb4dc5

- ts: 2026-10-08T20:56:46Z
- lane: gemini
- task_id: task-efb7410b63fb
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: 929a2723325a876b
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 21091
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f420dfdb4dc5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f420dfdb4dc5.txt

## Output excerpt

```rust
//! `audit` – deterministic ledger integrity and semantics checks.
//!
//! The module owns a small public API of audit functions that operate on a
//! slice of JSON‑encoded receipt‑envelopes (`Map<String, Value>`).  The
//! functions are pure: they report failures but never modify the input or
//! global state.
//!
//! Invariants
//! -----------
//! * **Determinism** – the same ledger state and audit mode always yields the
//!   same `Report`.  Useful for replay‑proofs and testing.
//! * **Statelessness** – all audit data are passed in directly; there is no
//!   hidden cache.
//! * **Partial ordering** – entries are processed in input order; this order
//!   matters for mutation and stale‑verification checks.
//!
//! Audit levels
//! -------------
//! * `integrity` – verifies JSON schema, hash‐chain, canonical field set and
//!   the
