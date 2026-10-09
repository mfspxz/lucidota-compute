# Burn execution exec-38a8d763f55a

- ts: 2026-10-08T20:41:20Z
- lane: nvidia
- task_id: task-d9cadf634d69
- kind: audit_rs (round 6)
- objective: audit indy-reads main.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2cbe2bd1fd48aae2
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19589
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-38a8d763f55a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-38a8d763f55a.txt

## Output excerpt

**PUBLIC API TABLE**  
*(no `pub fn` or `pub struct` defined in this file)*  

| Item | Contract (inputs → outputs, invariants) |
|------|------------------------------------------|
| — | — |

---

**EVIDENCE VIOLATIONS**  
*(places where a correctness claim is made without an evidentiary path)*  

| Line | Claim / Action | Missing Evidence |
|------|----------------|------------------|
| 26   | `tracing::info!("indy-reads listening on {}", addr);` – asserts the server will listen on `addr` before the bind operation succeeds. | No proof that the bind will succeed; the statement is speculative. |
| 27   | `let listener = tokio::net::TcpListener::bind(&addr).await.unwrap();` – assumes the bind succeeds. | No error handling; if bind fails the claim of a valid listener is unverified. |
| 28   | `axum::serve(listener, app).await.unwrap();` – assumes the HTTP server will run without error. | No evidence that serve will not return an error (e.g., shutdown, IO failure). |

---

**PANIC SURFACES**  
*(all `unwrap`, `expect`, `panic!`, `unreachable!` outside `#[cfg(test)]`)*  

| Line | Code | Severity | One‑line Fix |
|------|------|----------|--------------|
| 27   | `.await.unwrap();` (on `TcpListener::bind`) | High – crashes the process if the address is unavailable or permission denied. | Replace with `let listener = match tokio::net::TcpListener::bind(&addr).await { Ok(l) => l, Err(e) => { tracing::error!("bind failed: {e}"); std::process::exit(1); } };` |
| 28   | `.await.unwrap();` (on `axum::serve`) | High – crashes on any serve error (e.g., abrupt shutdown, IO error). | Replace with `if let Err(e) = axum::serve(listener, app).await { tracing::error!("serve error: {e}"); }` (or propagate `Result<()>` from `main`). |

---

**TOP 3 RISKS**  

| # | Risk | Why it’s consequential | Concrete Remediation |
|---|------|------------------------|----------------------|
| 1 | **Unchecked bind failure** (line 27) | A failed bind (port already in use, lack of privileges) triggers a panic, taking down the entire service with no diagnostic beyond the panic message. | Handle the `Result` from `TcpListener::bind`, log the error, and exit with a non‑zero status (or retry with back‑off). |
| 2 | **Unchecked serve failure** (line 28) | Errors during request serving (e.g., connection aborts, resource exhaustion) cause a panic, losing in‑flight requests and leaving no clean shutdown path. | Change `main` to return `Result<()>` and use `?` on the serve future, or match on the error and log before exiting. |
| 3 | **No graceful shutdown signal handling** | The process cannot respond to SIGTERM/SIGINT, preventing zero‑downtime reloads and leaving sockets open on container orchestration platforms. | Insert a shutdown listener (e.g., `tokio::select! { _ = axum::serve(...) => {}, _ = signal::ctrl_c() => {} }`) and close the listener before exiting. |
