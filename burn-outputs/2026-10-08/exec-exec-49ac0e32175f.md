# Burn execution exec-49ac0e32175f

- ts: 2026-10-08T20:31:41Z
- lane: nvidia
- task_id: task-e26facb91f10
- kind: audit_rs (round 3)
- objective: audit indy-reads main.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9225a9f18b52ae60
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21684
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-49ac0e32175f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-49ac0e32175f.txt

## Output excerpt

**PUBLIC API TABLE**  
*(no `pub fn` or `pub struct` defined in this file)*  

| Item | Contract (inputs → outputs, invariants) |
|------|------------------------------------------|
| — | — |

---

**EVIDENCE VIOLATIONS**  
*Places where a claim is made (or implied) without an evidentiary path to prove it.*

| Line | Claim / Implication | Why it lacks evidence |
|------|---------------------|-----------------------|
| 3‑6  | “Pipeline per turn … Every step emits a hash‑chained receipt.” | The comment asserts a security property (hash‑chaining) but the file contains no code, tests, or documentation showing how the receipt is generated, hashed, or chained. No invariant or proof is presented. |

---

**PANIC SURFACES**  
*All `unwrap`, `expect`, `panic!`, `unreachable!` outside `#[cfg(test)]`.*

| Line | Code | Severity | Suggested fix |
|------|------|----------|---------------|
| 26   | `let listener = tokio::net::TcpListener::bind(&addr).await.unwrap();` | **High** – failure to bind (e.g., port already in use, lack of permission) aborts the process. | Replace with proper error handling: `match tokio::net::TcpListener::bind(&addr).await { Ok(l) => l, Err(e) => { tracing::error!("failed to bind: {e}"); std::process::exit(1); } }` |
| 27   | `axum::serve(listener, app).await.unwrap();` | **High** – any runtime error in the HTTP server (e.g., I/O error, handler panic) causes a panic. | Handle the result: `if let Err(e) = axum::serve(listener, app).await { tracing::error!("server error: {e}"); }` (or exit gracefully). |

---

**TOP 3 RISKS**

| Rank | Finding | Consequence | Concrete Remediation |
|------|---------|-------------|----------------------|
| 1 | **Unwrap on `TcpListener::bind`** (line 26) | Server crashes on start‑up if the port cannot be bound, leading to denial‑of‑service. | Implement error handling as shown above; log and exit with a non‑zero status, or allow retry with back‑off. |
| 2 | **Unwrap on `axum::serve`** (line 27) | Uncaught server errors panic the whole process, losing all ongoing connections and receipt streaming. | Propagate or log the error and shut down cleanly; consider using `axum::serve` inside a loop that restarts on transient failures. |
| 3 | **Unverified hash‑chained receipt claim** (lines 3‑6) | The system’s advertised integrity property may be false; auditors or users cannot trust the receipt stream without proof. | Add unit/integration tests that verify each step appends a cryptographic hash of the previous receipt, and expose the verification logic in a public API (e.g., `fn verify_chain(receipts: &[Receipt]) -> bool`). Document the algorithm and invariants. |
