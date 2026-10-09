# Burn execution exec-ddf87a57809f

- ts: 2026-10-08T20:53:40Z
- lane: gemini
- task_id: task-605e23667984
- kind: module_docs (round 0)
- objective: write module-level //! docs for lib.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: 0563044ff8228711
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 12584
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ddf87a57809f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ddf87a57809f.txt

## Output excerpt

```rust
//! canon — Canonical Engineering Authority (RFC‑002) core library.
//!
//! This crate implements the key plumbing for the receipt‑envelope pipeline
//! used by LUCIDOTA proof‑ledger.
//!
//! * `cjson` : Canonical JSON encoding/decoding as specified by RFC‑002.
//! * `context` : Cryptographic context construction and verification
//!   (key derivation, signatures, integrity checks).
//! * `store` : Persistent storage of tokenized receipts and related state,
//!   backed by the ledger’s storage engine.
//! * `time` : Ledger‑aware time stamps, NTP synchronization, and
//!   monotonic clock facilities.
//!
//! The library preserves the following invariants:
//! 1. All JSON data passed through `cjson` must be canonical, deterministic,
//!    and free of cyclic structures.
//! 2. Cryptographic contexts in `context` are immutable once finalized
//!    and require a valid key hierarchy.
//! 3. `store` guarantees write‑once guarantees for receipt envelopes
//!    and ensures ACID semantics over the underlying database.
//! 4. `time` offers a monotonic, authoritatively synchronised clock
//!   
