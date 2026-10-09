# Burn execution exec-9e4cbfe58341

- ts: 2026-10-08T20:54:11Z
- lane: gemini
- task_id: task-8902fe0b1203
- kind: module_docs (round 0)
- objective: write module-level //! docs for store.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: 3d386c28f928ff29
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 14687
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9e4cbfe58341"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9e4cbfe58341.txt

## Output excerpt

```rust
//! Module `store` implements the Canon Store for the LUCIDOTA proof‑ledger.
//! Each record kind (constitution, contracts, decisions, supersessions)
//! is persisted in its own hash‑chained, append‑only JSONL file.
//!
//! Core guarantees:
//! • Strict parsing – malformed JSON or missing required fields aborts
//!   with a `StoreError` (no silent skipping).  
//! • Append exclusivity – each write acquires an exclusive file lock
//!   and fsyncs before reporting success, guaranteeing durability.  
//! • Chain integrity – every entry includes a `prev_hash` pointing to
//!   the previous line; the whole log is auditable line by line.  
//! • Schema versioning – supports schema 1 (legacy prose) and schema 2
//!   (full set of §56 invariant fields). Only schemas between
//!   `SCHEMA_MIN_READ` and `SCHEMA` are accepted for read.
//!
//! API surface:
//! • `canon_dir()` – resolves storage root from `CANON_DIR` env or default.  
//! • `file_for(kind)` – resolves file path for a given kind.  
//! • `read_strict(kind)` – loads a record file, enforcing the above rules.  
//! • `StoreError` – rich error variant for I/O, corruption, chain, or semantic faults.  

