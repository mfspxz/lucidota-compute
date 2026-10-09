# Burn execution exec-f7cc8660dd79

- ts: 2026-10-08T21:13:32Z
- lane: gemini
- task_id: task-5e197125d71e
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: f694e11ca5c59f92
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 16950
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f7cc8660dd79"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f7cc8660dd79.txt

## Output excerpt

```rust
//! The `audit` module implements a deterministic audit envelope for the
//! Proof‑Ledger.
//!
//! The audit is split into *levels*; each level imposes a stronger set of
//! checks while still being deterministic: the same ledger and mode
//! always produce the same result.
//!
//! - **integrity** – JSON schema validity, canonical form, hash chain and
//!   recorded timestamps.  Relies on `ledger::verify_chain` to enforce the
//!   I3 (parsed) and I4 (schema‑checked) invariants for every entry.
//! - **semantics** – fold the entries via `model::fold` to ensure no orphans,
//!   immutable claims, valid dimensions, actors and timestamps.  It tracks the
//!   latest `assertion` per claim/dimension pair and flags any
//!   stale verifications that pre‑date that assertion.
//! - **evidence** – requires a probing contract for every dimension that
//!   has ever been asserted or verified, ensuring that any claimed
//!   property is backed by observable data.
//! - **freshness** –
