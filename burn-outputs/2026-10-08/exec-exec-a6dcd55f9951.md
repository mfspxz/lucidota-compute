# Burn execution exec-a6dcd55f9951

- ts: 2026-10-08T20:47:53Z
- lane: nvidia
- task_id: task-3759348ab3e9
- kind: audit_rs (round 8)
- objective: audit indy-reads main.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 33f458d68c9e59cb
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23876
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a6dcd55f9951"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a6dcd55f9951.txt

## Output excerpt

**1. PUBLIC API TABLE**  
| Item | Contract (inputs → outputs, invariants) |
|------|------------------------------------------|
| *None* | The file defines no `pub fn` or `pub struct`. All symbols are private or re‑exported from crates. |

**2. EVIDENCE VIOLATIONS**  
| Location | Claim made (could be recorded as PROVEN/verified) | Missing evidence path |
|----------|---------------------------------------------------|-----------------------|
| Lines 2‑3 (comment) | “Every step emits a hash‑chained receipt. The receipt stream goes over WebSocket.” | No call to a receipt‑emitting function or WebSocket send appears in this file; the claim is not backed by code. |
| Line 19 (`tracing::info!`) | Implies the server is ready to emit receipts. | No instrumentation that records a receipt hash or forwards it over WS. |

**3. PANIC SURFACES**  
| Line | Kind | Severity | One‑line fix |
|------|------|----------|--------------|
| 22 | `let listener = tokio::net::TcpListener::bind(&addr).await.unwrap();` | **High** – crashes on bind failure (e.g., port in use). | `let listener = match tokio::net::TcpListener::bind(&addr).await { Ok(l) => l, Err(e) => { tracing::error!("bind failed: {e}"); std::process::exit(1); } };` |
| 25 | `axum::serve(listener, app).await.unwrap();` | **High** – crashes if serving fails (e.g., I/O error during runtime). | `if let Err(e) = axum::serve(listener, app).await { tracing::error!("serve failed: {e}"); std::process::exit(1); }` |

**4. TOP 3 RISKS**  

| # | Finding | Consequence | Concrete remediation |
|---|---------|-------------|----------------------|
| 1 | Unwrap on `TcpListener::bind` (line 22) | Server aborts on startup if the port cannot be bound, causing downtime. | Replace `unwrap` with proper error handling that logs and exits with a non‑zero status (see fix above). |
| 2 | Unwrap on `axum::serve` (line 25) | Runtime panic during request handling brings down the whole process. | Handle the `Result` from `serve`, log the error, and shut down gracefully (see fix above). |
| 3 | No receipt‑emission evidence (lines 2‑3, 19) | Claims of proof‑ledger compliance cannot be verified; audit fails. | Integrate receipt generation into the request pipeline (e.g., after `governor.decide`) and push each hash‑chained receipt over the WebSocket route defined in `api::router`. Add a test that mocks the governor and asserts a receipt is sent. |

**Deterministic CI checks for each finding**

1. **Unwrap detection** – Run `cargo clippy -- -W unwrap_used` (or a simple grep: `grep -R '\.unwrap\(\)' src/ --exclude-dir=target`). CI fails if any unwrap appears outside `#[cfg(test)]`.  
2. **Serve/bind error handling** – Same unwrap check catches both lines 22 and 25; the fix removes the unwraps, so the check passes.  
3. **Receipt‑emission evidence** – Add a CI step: `grep -R 'receipt' src/ --exclude-dir=target | grep -q 'emit\|send' || (echo "No receipt emission found"; exit 1)`. This fails when the codebase lacks any call containing “emit” 
