# Burn execution exec-2a4e16ef0018

- ts: 2026-10-08T21:14:11Z
- lane: gemini
- task_id: task-bec00d9f2a34
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: 641cc76326e6c3ae
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 15642
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2a4e16ef0018"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2a4e16ef0018.txt

## Output excerpt

//! Audit module for the LucidOTA proof‑ledger.
//!
//! It implements deterministic audit levels that validate a sequence of
//! JSON log entries (`entries: &[Map<String, Value>]`) read from the ledger.
//! Each level is a pure function that augments a mutable `Report` with
//! failures, warnings and a count of processed entries.
//! The module is a core part of the receipt‑envelope processing pipeline,
//! ensuring that a ledger state can be reproduced with no hidden state
//! or timing gaps.
//!
//! # Audit Levels
//! - **`integrity`** – checks JSON validity, schema, hash chain, and
//!   that each entry contains the required fields (`kind`, `schema`,
//!
