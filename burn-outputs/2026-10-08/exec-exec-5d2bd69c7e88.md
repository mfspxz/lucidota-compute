# Burn execution exec-5d2bd69c7e88

- ts: 2026-10-08T20:29:04Z
- lane: nvidia
- task_id: task-07b178175742
- kind: audit_rs (round 3)
- objective: audit canon.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: bc842ca1ecddefbb
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24218
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5d2bd69c7e88"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5d2bd69c7e88.txt

## Output excerpt

**PUBLIC API TABLE**  
| Symbol | Type | Contract (inputs → outputs, invariants) |
|--------|------|------------------------------------------|
| `pub fn canonical(v: &Value) -> Result<String, String>` | Function | **Input:** any `serde_json::Value`. **Output:** `Ok(String)` containing the canonical JSON representation **iff** `v` is a JSON object at the top level; otherwise `Err(String)`. **Invariants:** output is UTF‑8, compact (no insignificant whitespace), object keys are sorted lexicographically, no floating‑point numbers are present. |
| `pub fn canonical_any(v: &Value) -> Result<String, String>` | Function | **Input:** any `serde_json::Value`. **Output:** `Ok(String)` with the canonical byte string for the value (objects key‑sorted, compact) **iff** the value contains no floats; otherwise `Err(String)`. **Invariants:** same as `canonical` but accepts any JSON value (arrays, scalars) as long as no floats appear. |
| `pub fn hash_record(v: &Value) -> Result<String, String>` | Function | **Input:** any `serde_json::Value`. **Output:** `Ok(String)` holding the lowercase hex SHA‑256 digest of the canonical bytes produced by `canonical(v)`. **Invariants:** deterministic; returns error if `canonical(v)` fails (e.g., top‑level not object or floats present). |

---

**EVIDENCE VIOLATIONS** (claims in comments/docstrings lacking a verifiable path in the code)

| Line | Claim / Comment | Why it lacks evidence |
|------|-----------------|-----------------------|
| 3 | “object keys sorted (serde_json::Map is BTreeMap‑backed: sorted by default)” | Relies on an implementation detail of `serde_json::Map`; no explicit sorting or type assertion guarantees order across crate versions. |
| 5 | “integers only for numbers in our schema (no float formatting ambiguity)” | The code only rejects `n.is_f64()`; it does not prove that all numbers in the schema are integers (e.g., it does not reject non‑integral values encoded as integers). |
| 6 | “no duplicate keys (parser rejects)” | `serde_json`’s parser **does not** reject duplicate
