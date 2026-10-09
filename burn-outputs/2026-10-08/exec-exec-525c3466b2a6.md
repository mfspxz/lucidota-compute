# Burn execution exec-525c3466b2a6

- ts: 2026-10-08T20:53:27Z
- lane: gemini
- task_id: task-fc735956eb7e
- kind: module_docs (round 0)
- objective: write module-level //! docs for context.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: 81fca9492cc5cae1
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 7897
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-525c3466b2a6"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-525c3466b2a6.txt

## Output excerpt

```rust
//! # Context Receipt
//!
//! Provides the deterministic `Receipt` for a *Canon* project.
//! The receipt is a triple‑hashed, byte‑identical body plus its SHA‑256
//! digest. It contains:
//! 1. The canonical **state chain** from the local store (`store`)
//! 2. The current **Proof Ledger** status (queried via `PL_BIN`)
//! 3. A **generation timestamp** (non‑authoritative).
//!
//! ## Key invariants
//! * The body is **deterministic** – identical local store and
//!   identical PL state produce the same UTF‑8 string.
//! * The hash is a SHA‑256 over the body, guarantees authenticity.
//! * Failure to reach the PL binary is recovered: the receipt degenerates
//!   gracefully (section §5).
//!
//! ## Construction pipeline
//! 1. `build(project)` reads all kindled archetypes, verifies chain
//!    consistency, and assembles a sorted, canonical layout.
//! 2. It generates the JSON body (`body`) and its hash (`hash`).
//! 3. `Receipt` is returned. The host plumbing (e.g., `lucidota-srv`)
//!    wraps it into a receipt envelope, signs it, and sends it to
//!    the verifier.
//!
//! This module is *pure* – it does not modify the store or PL; it only
//! consumes current data, mirroring the contract of the ENGINEERING
//! CONTEXT RECEIPT (§16, §44‑§45).
```
