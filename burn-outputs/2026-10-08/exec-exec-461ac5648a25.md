# Burn execution exec-461ac5648a25

- ts: 2026-10-08T20:44:34Z
- lane: nvidia
- task_id: task-aab264b72e77
- kind: audit_rs (round 7)
- objective: audit indy-reads main.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8f5da67b00c77633
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19615
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-461ac5648a25"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-461ac5648a25.txt

## Output excerpt

**Internal reasoning (≤300 tokens)**  
The file defines only `main`. No `pub fn`/`pub struct` appear here, so the API table is empty. Comments describe the turn pipeline and receipt chaining but give no evidence → evidence violations. Two `unwrap()` calls (listener bind and axum serve) can panic; treat as high severity. Top risks: unchecked bind/serve errors, missing graceful shutdown, and unverified correctness claims about the receipt pipeline.

---

### 1. PUBLIC API TABLE  
| Item | Signature | Contract (inputs → outputs, invariants) |
|------|-----------|------------------------------------------|
| *none* | – | No `pub fn` or `pub struct` declared in this file. |

---

### 2. EVIDENCE VIOLATIONS  
| Line | Claim (as written) | Missing evidence path |
|------|--------------------|-----------------------|
| 2‑5  | “Pipeline per turn: utterance → governor.select_provider → provider.call → governor.decide → validate → response → turn.state → receipt. Every step emits a hash‑chained receipt. The receipt stream goes over WebSocket.” | No test, instrumentation, or proof that each step actually emits a hash‑chained receipt or that the WS stream carries them. |
| 2‑5  | “Indy_Reads server: Axum HTTP + WebSocket, static web UI.” | No verification that the server indeed serves static UI, binds HTTP/WebSocket, or that the UI is correctly served. |

---

### 3. PANIC SURFACES  
| Line | Expression | Severity | One‑line fix |
|------|------------|----------|--------------|
| 23   | `let listener = tokio::net::TcpListener::bind(&addr).await.unwrap();` | High – prevents server start on bind failure (e.g., port in use, permission). | `let listener = tokio::net::TcpListener::bind(&addr).await.expect("Failed to bind to address");` **or** propagate `Result` and exit with non‑zero code. |
| 25   | `axum::serve(listener, app).await.unwrap();` | High – crashes on any serve error (e.g., I/O, handler panic). | `if let Err(e) = axum::serve(listener, app).await { tracing::error!("Server error: {e}"); std::process::exit(1); }` |

---

### 4. TOP 3 RISKS  

| # | Risk | Why consequential | Concrete remediation |
|---|------|-------------------|----------------------|
| 1 | **Unchecked `unwrap` on listener bind** – server panics on startup failure, leaving no diagnostic and requiring manual restart. | High availability impact; can be triggered by port conflict or lack of privileges. | Replace `unwrap` with proper error handling: log the error, return a non‑zero exit code, and optionally retry with back‑off. |
| 2 | **Unchecked `unwrap` on `axum::serve`** – any runtime error (e.g., handler panic, connection abort) crashes the whole process, dropping in‑flight receipts and breaking WS clients. | Loss of receipt stream, broken WebSocket contracts, and no graceful degradation. | Change `main` to return `Result<(), Box<dyn std::error::Error>>`, use `?` on `serve`, and implement a shutdown signal handler that drops the listener cleanly. |
| 3 | **Unverified correctness claims
