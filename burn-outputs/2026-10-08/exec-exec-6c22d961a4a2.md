# Burn execution exec-6c22d961a4a2

- ts: 2026-10-08T21:02:00Z
- lane: gemini
- task_id: task-0c7f5826dfef
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: eabbae6dcd2d4fd5
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 8137
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6c22d961a4a2"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6c22d961a4a2.txt

## Output excerpt

```rust
//! `audit` – deterministic post‑ledger validation for Proof‑Ledger evidence.
//!
//! The module supplies a collection of pure‑functions that walk the
//! ledger’s entry stream and report 5 audit modes (integrity, semantics,
//! evidence, freshness, re‑probe).  A mode is *deterministic*: the same
//! ledger + same mode flags always produce an identical `Report`.
//!
//! # Invariants
//! * Each audit operates only on the in‑memory slice of entries, never
//!   mutating the ledger or external state.
//! * `FRESHNESS_WINDOW_SECS` (`24h`) and `CLOCK_SKEW_SECS` (`5m`) bound
//!   allowed time skew; violations become failures.
//! * Chain integrity relies on `ledger::verify_chain`, which guarantees
//!   hash‑chain and canonical form verification (the canonicalisation
//!   invariant is enforced by that single call).
//! * `model::fold` ensures no orphan or mutated claims and validates
//!   dimensions, making semantics a sound check.
//!
//! # Pipeline integration
//! After a receipt envelope is parsed and appended, the audit functions
//! are invoked to produce a `Report`. 
