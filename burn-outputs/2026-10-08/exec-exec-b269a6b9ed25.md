# Burn execution exec-b269a6b9ed25

- ts: 2026-10-08T20:59:26Z
- lane: nvidia
- task_id: task-37b6302c1c57
- kind: audit_rs (round 12)
- objective: audit cjson.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d6de3977720bf9f6
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15528
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b269a6b9ed25"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b269a6b9ed25.txt

## Output excerpt

**PUBLIC API TABLE**  
| Symbol | Type | Contract (inputs → outputs, invariants) |
|--------|------|------------------------------------------|
| `canonical` | `pub fn canonical(v: &Value) -> Result<String, String>` | Takes a JSON `Value`; returns its CANON‑serialized UTF‑8 string (sorted object keys, no whitespace, integers only) or an error if the top‑level is not an object or a float is present. |
| `hash_record` | `pub fn hash_record(v: &Value) -> Result<String, String>` | Takes a JSON `Value`; returns the hex‑encoded SHA‑256 of its CANON bytes **including** any `"hash"` field present (see Evidence Violations). Errors propagate from `canonical`. |

**EVIDENCE VIOLATIONS**  
- Line 3 comment claims “schema version always present” but the code never checks for or enforces a schema‑version field.  
- Line 4 comment states `hash(record) = SHA-256(canonical bytes of record without its "hash" field)`, yet `hash_record` (lines 48‑51) hashes the full canonical bytes, including any `"hash"` field that may exist in the input.  

**PANIC SURFACES**  
- No `unwrap`, `expect`, `panic!`, or `unreachable!` appear outside `#[cfg(test)]`. → *None*.

**TOP 3 RISKS & REMEDIATIONS**  
1. **Missing schema‑version enforcement** – Records lacking the required version field are still considered valid, violating the spec.  
   *Fix:* In `canonical`, after confirming the top‑level is an object, verify that it contains a key `"schema_version"` (or similar) with a valid value; return an error otherwise.  

2. **Hash includes the `"hash"` field** – If a record already contains a `"hash"` field, the computed hash will incorporate that field, breaking the intended self‑contained hash and enabling potential tampering.  
   *Fix:* Before hashing, strip the `"hash"` key from the canonical `Value` (e.g., `let mut c_obj = serde_json::to_value(&c)?; c_obj.as_object_mut().map(|m| m.remove("hash"));`), then compute the SHA‑256 of the resulting canonical bytes.  

3. **Error messages expose internal details via `e.to_string()`** – While low‑severity, returning the raw serde error string could leak implementation specifics in production.  
   *Fix:* Map serde errors to a generic, domain‑specific message (e.g., `Err("canonical: JSON serialization failed".into())`).
