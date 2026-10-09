# Burn execution exec-cf4aff98e967

- ts: 2026-10-08T21:13:51Z
- lane: nvidia
- task_id: task-0790a16fe9e3
- kind: audit_rs (round 16)
- objective: audit indy-reads main.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7fa56cc952325cfc
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13066
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-cf4aff98e967"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-cf4aff98e967.txt

## Output excerpt

**PUBLIC API TABLE**  
*(none – `main.rs` defines no `pub fn` or `pub struct`)*  

---

**EVIDENCE VIOLATIONS**  
*(no explicit PROVEN/verified claims appear in this file; all statements are either implementation or commentary)*  

---

**PANIC SURFACES**  

| Line | Code (excerpt)                              | Severity | One‑line fix                                                            |
|------|---------------------------------------------|----------|-------------------------------------------------------------------------|
| 27   | `let listener = tokio::net::TcpListener::bind(&addr).await.unwrap();` | High     | `let listener = match tokio::net::TcpListener::bind(&addr).await { Ok(l) => l, Err(e) => { tracing::error!("bind failed: {e}"); std::process::exit(1); } };` |
| 28   | `axum::serve(listener, app).await.unwrap();` | High     | `if let Err(e) = axum::serve(listener, app).await { tracing::error!("server error: {e}"); }` |

---

**TOP 3 RISKS**

1. **Unchecked socket bind failure** – If the chosen port is unavailable or the process lacks permission, `unwrap` aborts the whole binary, leaving no diagnostics.  
   *Remediation:* Replace the `unwrap` with proper error handling that logs the failure and exits with a non‑zero status (see fix above).

2. **Unchecked serve failure** – Runtime errors (e.g., handler panics, I/O errors) during `axum::serve` are silently turned into a panic, causing abrupt termination and loss of in‑flight connections.  
   *Remediation:* Await the serve future without `unwrap`, log any error, and optionally attempt a graceful shutdown.

3. **Missing graceful‑shutdown signal handling** – The server has no way to respond to SIGTERM/SIGINT, so active WebSocket connections are dropped abruptly when the container/orchestrator stops the process.  
   *Remediation:* Integrate `tokio::signal::ctrl_c()` (or OS‑specific signals) and pass the resulting future to `axum::serve_with_graceful_shutdown`, allowing ongoing requests/receipts to complete before exit.
