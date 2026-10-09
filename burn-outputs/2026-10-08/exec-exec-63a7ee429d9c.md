# Burn execution exec-63a7ee429d9c

- ts: 2026-10-08T21:01:38Z
- lane: nvidia
- task_id: task-07748f67dc8f
- kind: audit_rs (round 13)
- objective: audit canon.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5cc739283343a9c7
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 32085
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-63a7ee429d9c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-63a7ee429d9c.txt

## Output excerpt

**1. PUBLIC API TABLE**

| Pub Item | Contract (inputs → outputs, invariants) |
|----------|------------------------------------------|
| `pub fn canonical(v: &Value) -> Result<String, String>` | Input: any JSON `Value`. Output: UTF‑8 string that is the compact, key‑sorted JSON representation **iff** `v` is a JSON object; otherwise `Err`. Invariant: on success the returned string contains no insignificant whitespace and all object keys appear in lexicographic order. |
| `pub fn canonical_any(v: &Value) -> Result<String, String>` | Input: any JSON `Value`. Output: compact JSON string of `v` after recursively sorting object keys (same transformation as `canonical` for objects). Invariant: never returns a string with whitespace; preserves all non‑object values unchanged except for ordering of object keys. |
| `pub fn hash_record(v: &Value) -> Result<String,
