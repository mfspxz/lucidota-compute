# Burn execution exec-44dbe2053ca4

- ts: 2026-10-08T21:09:40Z
- lane: nvidia
- task_id: task-26c1cc69b129
- kind: audit_rs (round 15)
- objective: audit cjson.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f6cd700cb63501f9
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 37218
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-44dbe2053ca4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-44dbe2053ca4.txt

## Output excerpt

**PUBLIC API TABLE**

| Pub Item | Signature | Contract (inputs → outputs, invariants) |
|---|---|---|
| `canonical` | `pub fn canonical(v: &Value) -> Result<String, String>` | **Input:** any `serde_json::Value`; must be a JSON object (top‑level). **Output:** `Ok(String)` containing the CANON‑canonical UTF‑8 JSON (sorted keys, no insignificant whitespace, integers only) or `Err(String)` if the value is not an object or contains a float. **Invariant:** deterministic output for equal inputs; never returns a string with whitespace or floats. |
| `hash_record` | `pub fn hash_record(v: &Value) -> Result<String, String>` | **Input:** any `serde_json::Value`; must be a JSON object (delegated to `canonical`). **Output:** `Ok(String)` – lower‑case hex SHA‑256 of the canonical bytes **excluding** a possible `"hash"` field (per spec). **Invariant:** on success returns a 64‑character hex string; propagates any error from `
