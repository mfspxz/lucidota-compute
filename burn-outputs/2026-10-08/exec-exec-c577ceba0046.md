# Burn execution exec-c577ceba0046

- ts: 2026-10-08T20:52:58Z
- lane: gemini
- task_id: task-29b613426c5c
- kind: module_docs (round 0)
- objective: write module-level //! docs for probe.rs
- task_class: inference value: 0.25
- governor_chosen: ai-router/ai-router-free@worker-2026-10-07
- strategy: single
- decision_hash: d6bc97263578464c
- decision_reason: chose ai-router/ai-router-free@worker-2026-10-07: priority=P3, effective_quality=UNKNOWN (no quality data), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: overridden
- executed_on: ai-router-free
- status: success latency_ms: 7789
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c577ceba0046"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c577ceba0046.txt

## Output excerpt

```rust
//! # Probe module
//!
//! This module defines the schema and helpers for *typed probes* – declarative
//! health checks used by the receipt‑envelope pipeline.  A probe is **not** an
//! execution, only a description of what should succeed (`pass`), fail (`fail`),
//! error (`error`) or timeout (`timeout`).  
//!
//! ### Probe kinds
//! * `Command` – a non‑shell command (`exec` array).  
//! * `Http` – a real typed HTTP request (`method`, `url`, expected status and optional
//!   body substring).  
//! * `Shell` – a string script; this representation is explicitly
//!   discouraged and should be avoided.  
//! * `File` – verify a file exists, optional SHA‑256 hash and minimum size.  
//! * `UnixSocket` – connect to a domain socket, optionally send bytes and
//!   expect a reply fragment.  
//! * `Contract` – load a JSON document and assert dotted‑path values.  
//!
//! All probes are parsed from JSON via `parse(v: &Value)`.  Parsing enforces
//! structural validity (required fields, correct types) and returns a
//! `ProbeDef`.  The module calculates outbound‑proxy usage (`proxy_for`) to
//! respect environment variables `*_proxy` and `no_proxy` for outbound HTTP
//! probes.  
//!
//! The `ProbeOutcome` struct captures the result of an execution:
//! * `result` – `"pass" | "fail" | "error" | "timeout"`
//! * `exit_code` – probe process exit code  
//! * `stdout_digest` & `stderr_digest` – SHA‑256 of the captured streams  
//! * `duration_ms` – wall‑clock time taken.  
//!
//! Invariants:
//! * No shell commands
