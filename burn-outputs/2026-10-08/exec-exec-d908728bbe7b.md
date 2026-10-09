# Burn execution exec-d908728bbe7b

- ts: 2026-10-08T20:36:54Z
- lane: nvidia
- task_id: task-e3f5e800a957
- kind: audit_rs (round 5)
- objective: audit cjson.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7de27315ebb347e9
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27315
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d908728bbe7b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d908728bbe7b.txt

## Output excerpt

**PUBLIC API TABLE**  
- `pub fn canonical(v: &Value) -> Result<String, String>` – Input: any `serde_json::Value`. Output: compact, UTF‑8, key‑sorted JSON string if `v` is an object; otherwise `Err`. Invariant: returned string contains no insignificant whitespace, only integer numbers, and object keys are lexicographically sorted.  
- `pub fn hash_record(v: &Value) -> Result<String, String>` – Input: any `serde_json::Value`. Output: hex‑encoded SHA‑256 of the canonical bytes of `v` (including any existing `"hash"` field). Invariant: deterministic for
