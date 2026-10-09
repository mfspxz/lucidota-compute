# Burn execution exec-b976e8e9fee1

- ts: 2026-10-08T20:52:10Z
- lane: gemini
- task_id: task-46d202c5ff8f
- kind: module_docs (round 0)
- objective: write module-level //! docs for ledger.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: f4578483d40f135b
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 12367
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b976e8e9fee1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b976e8e9fee1.txt

## Output excerpt

```rust
//! # Ledger I/O
//!
//! This module handles the on‑disk representation of the
//! proof‑ledger.  It enforces a *strict* contract:
//!
//! * Each non‑empty line is a JSON object with `"schema": 1`.
//! * Every entry contains a `"hash"` that hashes both the entry itself
//!   and the previous entry’s hash, forming a chain.
//! * The file is written with `append` plus `fsync` and an exclusive
//!   lock to guarantee atomicity and serialise writers.
//! * If the file is truncated, contains invalid JSON, or breaks the
//!   hash chain, the module aborts immediately with a `LedgerError`
//!   (corruption is a hard failure, never skipped).
//!
//! The exported API:
//!
//! * `ledger_path()` – location of the ledger JSONL file.
//! * `read_strict()` – returns all verified ledger entries or fails.
//! * `append(entry)` – appends a new entry, automatically linking it
//!   to the current chain tail and fsync‑ing the file.
//! * `LedgerError` – detailed error reporting, including line numbers.
//!
//! The ledger drives the receipt‑envelope pipeline: every receipt
//! is written to the ledger, and each envelope validates the ledger
//! chain before processing.  The strict ordering guarantees that
//! audit trails are tamper‑evident and replay‑immune.
```
