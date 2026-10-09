# Burn execution exec-cbac30d8ab98

- ts: 2026-10-08T20:54:12Z
- lane: nvidia
- task_id: task-2cf019f9ec58
- kind: audit_rs (round 10)
- objective: audit indy-reads main.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 48e3a7870de8e39c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13464
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-cbac30d8ab98"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-cbac30d8ab98.txt

## Output excerpt

**PUBLIC API TABLE**  
| Item | Type | Contract (inputs → outputs, invariants) |  
|------|------|------------------------------------------|  
| *None* | – | No `pub fn` or `pub struct` defined in this file. |

**EVIDENCE VIOLATIONS** (claims in comments lacking any verification path in the code)  
- Lines 4‑9: Comment describes a pipeline where “every step emits a hash‑chained receipt” and “the receipt stream goes over WebSocket.” No receipt hashing, chaining, or WebSocket logic appears in the file.  

**PANIC SURFACES** (outside `#[cfg(test)]`)  
| Line | Panic source | Severity | One‑line fix |
|------|--------------|----------|--------------|
| 22 | `tokio::net::TcpListener::bind(&addr).await.unwrap()` | High | Replace with `match … { Ok(l) => l, Err(e) => { tracing::error!("bind failed: {e}"); std::process::exit(1); } }` |
| 24 | `axum::serve(listener, app).await.unwrap()` | High | Replace with `if let Err(e) = axum::serve(listener, app).await { tracing::error!("serve failed: {e}"); std::process::exit(1); }` |

**TOP 3 RISKS**  
1. **Unhandled network errors causing process panic** (lines 22, 24). If binding or serving fails, the server aborts abruptly, losing any in‑flight requests. *Remediation:* Propagate errors, log, and exit with a non‑zero status (as shown in the fix above).  
2. **Unverified receipt‑chaining and WebSocket claims** (comment lines 4‑9). The code currently implements neither receipt generation nor WebSocket streaming, yet the documentation asserts these properties. *Remediation:* Implement receipt hashing/chaining in the governor pipeline, expose a WebSocket endpoint via Axum, and add unit/integration tests that verify hash continuity and message delivery.  
3. **Missing graceful shutdown handling** (no signal listener). The process cannot finish active connections on SIGTERM/SIGINT, risking corrupted state. *Remediation:* Use `tokio::signal::ctrl_c()` (or Unix signals) to trigger a shutdown future, call `server.with_graceful_shutdown(shutdown_signal())`, and drain pending tasks before exit.
