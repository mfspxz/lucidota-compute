# Burn execution exec-1806ecac3a91

- ts: 2026-10-08T21:05:00Z
- lane: gemini
- task_id: task-5ff5c8b29798
- kind: module_docs (round 1)
- objective: write module-level //! docs for audit.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: a05716a0819b517a
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 13156
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1806ecac3a91"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1806ecac3a91.txt

## Output excerpt

//! # Audit Module
//! 
//! Provides deterministic auditing for ledger entries used in the
//! receipt‑envelope pipeline.  Each audit level is a pure function that
//! mutates a `Report` with failures, warnings and a count of processed
//! entries.  The module exposes:
//! * `integrity` – hash chain, JSON schema, canonical field presence.
//! * `semantics` – claim lifecycle, dimension validity
