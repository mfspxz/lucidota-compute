# Burn execution exec-8ca986d37991

- ts: 2026-10-08T20:53:55Z
- lane: gemini
- task_id: task-d2e40e1a16b2
- kind: module_docs (round 0)
- objective: write module-level //! docs for main.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: 54fb27e0ee05b6e1
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 13920
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8ca986d37991"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8ca986d37991.txt

## Output excerpt

```rust
//! # Canon CLI – RFC‑002 “Canonical Engineering Authority”
//!
//! This module implements the command‑line interface for the Canon proof‑ledger,
//! the authoritative source of all RFC‑002 decisions.  It reads and writes
//! canonical records in the `store` crate and validates them against the
//! schema used by the receipt‑envelope pipeline.
//!
//! ## Invariants
//! * All command arguments must be of the form `key=value`.
//! * Unknown fields are rejected as a usage error (exit 2).
//! * Record creation is validated; semantic errors return exit 4.
//! * Data integrity checks that read records trigger exit 3 on failure.
//!
//! ## Commands
//! * `add-principle` – creates a principle record (`id`, `statement`, `scope`, …).
//! * `add-segment` – creates a compliance or evidence segment (supported keys are defined in
//!   `store::KINDS`).
//!
//! Each command interprets `id` and `statement` alphanumerically, supports legacy
//! aliases (`text=`), and normalises list values via `as_list`.
//!
//! ## Pipeline integration
//! The CLI is typically invoked by the receipt‑envelope system after a signed
//! receipt is parsed.  The envelope supplies JSON values that are converted
//! into key/value pairs; the CLI validates them, writes them to the JSON‑file
//! store, and emits a simple status.  The `find_id` helper allows downstream
//! controllers to locate an arbitrary record by its unique identifier
