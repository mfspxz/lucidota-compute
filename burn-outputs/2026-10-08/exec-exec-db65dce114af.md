# Burn execution exec-db65dce114af

- ts: 2026-10-08T20:46:32Z
- lane: nvidia
- task_id: task-6dee89ab78ba
- kind: audit_rs (round 8)
- objective: audit cjson.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: eefb6954dc680228
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22270
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-db65dce114af"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-db65dce114af.txt

## Output excerpt

**PUBLIC API TABLE**  
| Symbol | Contract (inputs → outputs, invariants) |
|--------|------------------------------------------|
| `pub fn canonical(v: &Value) -> Result<String, String>` | **Input:** `serde_json::Value` (must be a JSON object). **Output:** Compact UTF‑8 JSON string with object keys sorted lexicographically, no insignificant whitespace, numbers only as integers. **Invariant:** Returns `Err` if the top‑level value is not an object or if any number is a float (`n.is_f64()` true). |
| `pub fn hash_record(v: &Value) -> Result<String, String>` | **Input:** `serde_json::Value` (object). **Output:** Hex‑encoded SHA‑256 of the canonical bytes produced by `canonical`. **Invariant:** Propagates any error from `canonical`; otherwise returns a deterministic 64‑character hex string. |

---

**EVIDENCE VIOLATIONS** (claims without verification
