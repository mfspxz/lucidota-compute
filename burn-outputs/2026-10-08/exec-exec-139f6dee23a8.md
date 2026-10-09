# Burn execution exec-139f6dee23a8

- ts: 2026-10-08T20:34:44Z
- lane: nvidia
- task_id: task-1e0c7f72b0b7
- kind: audit_rs (round 4)
- objective: audit indy-reads main.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c50d372048df6148
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11711
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-139f6dee23a8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-139f6dee23a8.txt

## Output excerpt

**PUBLIC API TABLE**  
| Item | Contract (inputs → outputs, invariants) |
|------|------------------------------------------|
| *(none)* | The file defines no `pub fn` or `pub struct`. All public items are imported from `governor`, `api`, `ai`, etc. |

**EVIDENCE VIOLATIONS**  
- **Lines 2‑5 (comment block)**: Claims “Every step emits a hash‑chained receipt. The receipt stream goes over WebSocket.” No corresponding code or evidence (e.g., hash chaining, WS transmission) is present in this file to substantiate the claim.  

**PANIC SURFACES**  
| Location | Severity | Fix (one‑line) |
|----------|----------|----------------|
| Line 22: `let listener = tokio::net::TcpListener::bind(&addr).await.unwrap();` | High – crashes if bind fails (e.g., address in use). | Replace with `let listener = match tokio::net::TcpListener::bind(&addr).await { Ok(l) => l, Err(e) => { tracing::error!("bind failed: {e}"); std::process::exit(1); } };` |
| Line 24: `axum::serve(listener, app).await.unwrap();` | High – crashes if serving fails (e.g., I/O error). | Replace with `if let Err(e) = axum::serve(listener, app).await { tracing::error!("serve failed: {e}"); std::process::exit(1); }` |

**TOP 3 RISKS**  
1. **Unhandled bind/serve failures** – causing abrupt process termination.  
   *Remediation:* Propagate errors, log, and exit gracefully as shown above.  
2. **Unverified receipt‑stream claim** – undermines auditability of the proof‑ledger.  
   *Remediation:* Add instrumentation (e.g., trace each receipt hash and WS send) and unit‑test that the stream is indeed hash‑chained and transmitted.  
3. **Missing configuration validation** – reliance on environment variable without range/sanity checks could lead to unexpected port binding.  
   *Remediation:* Validate `port` is within 1‑65535 and log a warning if default is used.  

*All line numbers refer to the provided source listing.*
