# Burn execution exec-7d468971c9af

- ts: 2026-10-08T20:25:05Z
- lane: nvidia
- task_id: task-3851138f13a2
- kind: audit_rs (round 1)
- objective: audit indy-reads main.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8911506e80cb0fd1
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13216
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-7d468971c9af"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7d468971c9af.txt

## Output excerpt

**PUBLIC API TABLE**  
| Item | Kind | Contract (inputs → outputs, invariants) |
|------|------|------------------------------------------|
| — | — | *No `pub fn` or `pub struct` defined in this file.* |

**EVIDENCE VIOLATIONS**  
| Line | Claim (from comments or docs) | Missing evidence path |
|------|------------------------------|-----------------------|
| 4‑6  | “Every step emits a hash‑chained receipt. The receipt stream goes over WebSocket.” | No WebSocket route, handler, or receipt‑emission logic appears in `main.rs`; the claim is not backed by any code in this file. |
| 13   | “indy‑reads listening on {addr}” (informational) | Logging is present, but the claim that a receipt stream is actually sent over WS lacks corresponding WS upgrade or message‑broadcast code. |

**PANIC SURFACES** (outside `#[cfg(test)]`)  
| Line | Expression | Severity | One‑line fix |
|------|------------|----------|--------------|
| 16   | `tokio::net::TcpListener::bind(&addr).await.unwrap()` | High (server fails to start on bind error) | `let listener = match tokio::net::TcpListener::bind(&addr).await { Ok(l) => l, Err(e) => { tracing::error!("bind failed: {e}"); std::process::exit(1); } };` |
| 17   | `axum::serve(listener, app).await.unwrap()` | High (server panic on serve error) | `if let Err(e) = axum::serve(listener, app).await { tracing::error!("serve failed: {e}"); }` |

**TOP 3 RISKS**  
1. **Unchecked bind/serve panics** – If the port is already in use or the O/S denies binding, the process aborts ungracefully. *Remediation:* Replace both `unwrap()` calls with proper error handling that logs and exits with a non‑zero status (see fix above).  
2. **Undocumented/WebSocket receipt claim** – The architecture comment promises a hash‑chained receipt stream over WS, yet no WS endpoint exists; this creates a mismatch between spec and implementation that could lead to missed audit evidence. *Remediation:* Either implement the WS route (e.g., using `axum::extract::ws::WebSocketUpgrade`) or remove the claim from comments/docs until the feature is added.  
3. **Silent port fallback misuse** – The code falls back to port 8080 when `PORT` is malformed or missing, which may hide configuration errors in production. *Remediation:* Validate the env var explicitly and return an error if it is set but not a valid u16, logging the problem before falling back.

---  

**Adversarial Re‑pass (weakest claim)**  
*Weakest claim:* “The receipt stream goes over WebSocket.”  
*Break:* Search the file for any `axum::extract::ws::WebSocketUpgrade`, `ws::Message`, or `tokio::net::TcpStream` usage that would upgrade an HTTP connection to WS. None appear; the only routes come from `api::router(state)` (not shown here), but without evidence in this file we cannot verify WS handling. Thus the claim is unsubstantiated and can be considered false until the WS implementation is demonstrated elsewhere or added to this module.
