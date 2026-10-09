# Burn execution exec-7b00af7b54ae

- ts: 2026-10-08T20:52:37Z
- lane: gemini
- task_id: task-f2215efcdfc9
- kind: module_docs (round 0)
- objective: write module-level //! docs for main.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: d509450df189d56e
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 8975
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-7b00af7b54ae"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7b00af7b54ae.txt

## Output excerpt

```rust
//! # Proof Ledger Protocol (PL‑1) – Main Executable
//!
//! The `pl` binary implements the evidence‑centric Proof Ledger Protocol:
//! it accepts key/value arguments, writes immutable records to the
//! checkpointed ledger, and emits exit codes that encode the outcome of
//! each operation.
//!  
//! ## Commands
//! * `claim` – record a new user claim (`kind=claim`).
//! * `assert` – attach evidence to an existing claim (`kind=assert`).
//! * `probe` – run a user‑defined probe script and record its report.
//! * `verify` and `status` – replay the audit gates (integrity,
//!   semantics, freshness) over the ledger, producing a verification
//!   report.  
//!  
//! ## Invariants
//! * Every ledger entry is JSON, immutable, and time‑stamped.
//! * Claimed IDs must be unique; duplicate claims with differing text
//!   cause a schema error (exit 4).  
//! * A genuine re‑verification produces two distinct `run_id`s, while
//!   a copied record has one; the audit’s replay detector uses this to
//!   distinguish them.
//! * The audit gates are applied sequentially: integrity → semantics
//!   → freshness; failure at any step prevents folding to VCED.
//!  
//! ## Receipt–Envelope Pipeline
//! 1. **Receipt (or claim/prove command)**: loads the ledger,
//!    validates arguments, and appends a JSON envelope (claim, assert,
//!    probe‑report, or probe‑error).  
//! 2. **Envelope**: all entries are formatted uniformly and stored
//!    transactionally.  
//! 3. **Ledger**: the file‑based, checkpointed persistence layer.  
//!
