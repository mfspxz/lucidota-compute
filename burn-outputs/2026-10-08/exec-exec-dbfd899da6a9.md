# Burn execution exec-dbfd899da6a9

- ts: 2026-10-08T20:53:18Z
- lane: gemini
- task_id: task-59d674af0869
- kind: module_docs (round 0)
- objective: write module-level //! docs for cjson.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: 0aaa1da69dd487fb
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 11535
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-dbfd899da6a9"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-dbfd899da6a9.txt

## Output excerpt

```rust
//! Canonical JSON (CANON) v1 for the LucidOTA proof‑ledger.
//!
//! * **Serialization discipline** – follows PL §23: UTF‑8 bytes, sorted object keys,
//!   no insignificant whitespace, raw integer representation only (no floating point).
//! * **Top‑level invariant** – the JSON value must be an object; all inner objects are
//!   recursively sorted while arrays preserve element order.
//! * **Number invariant** – floats are disallowed; any appearance of a non‑integer
//!   number causes an error.
//! * **Hash invariant** – the "`hash`" field, if present, is ignored when computing
//!   the canonical representation used for hashing.
//!
//! ## Public API
//! * `canonical(v: &Value) -> Result<String, String>`
//!   Serializes `v` into canonical UTF‑8 JSON while enforcing invariants.
//! * `hash_record(v: &Value) -> Result<String, String>`
//!   Computes the SHA‑256 hex digest of the canonical bytes of `v` (excluding its
//!   own "`hash`" field). This digest is used as the record identifier in receipts.
//!
//! ## Pipeline placement
//! During the receipt‑envelope pipeline, records are first parsed into `serde_json::Value`,
//! then passed through `canonical` to obtain a stable representation. The resulting
//! hash is embedded in the envelope, enabling deterministic verification by any
//! verifier that replicates the same canonicalisation process.
//!
//! The
