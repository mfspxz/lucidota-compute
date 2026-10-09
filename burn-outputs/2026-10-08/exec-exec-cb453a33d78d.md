# Burn execution exec-cb453a33d78d

- ts: 2026-10-08T20:13:02Z
- lane: nvidia
- task_id: task-4a8442c34c56
- kind: audit_rs (round 0)
- objective: audit cjson.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e888025313c8dd57
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22624
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-cb453a33d78d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-cb453a33d78d.txt

## Output excerpt

**1. PUBLIC API TABLE**

| Pub Item | Signature | Contract (inputs → outputs, invariants) |
|----------|-----------|------------------------------------------|
| `canonical` | `pub fn canonical(v: &Value) -> Result<String, String>` | **Input:** a JSON value that must be a JSON object at the top level. **Output:** UTF‑8 string containing the object with all keys sorted lexicographically at every nesting level, no insignificant whitespace, numbers only (no floats). **Invariant:** If the input is not an object, returns `Err`. If any nested number is a float, returns `Err`. |
| `hash_record` | `pub fn hash_record(v: &Value) -> Result<String, String>` | **Input:** a JSON value (expected to be a CANON‑record object). **Output:** hex‑encoded SHA‑256 digest of the canonical byte representation of the record. **Invariant:** Propagates any error from `canonical`. No additional validation is performed. |

*(No `pub struct` or other public items are present.)*



**2. EVIDENCE VIOLATIONS**  
*(Places where a claim in the documentation/comments could be recorded as “PROVEN” without a corresponding evidence path in the code.)*

| Line | Claim (from comment) | Missing Evidence / Violation |
|------|----------------------|------------------------------|
| 2    | “schema version always present.” | No code checks for the existence (or value) of a schema‑version field; a record lacking it is still accepted. |
| 4    | “hash(record) = SHA‑256(canonical bytes of record **without its** `"hash"` field).” | `hash_record` (lines 48‑51) hashes the canonical bytes of the *entire* object, including any `"hash"` field that might be present. The exclusion of the `"hash"` field is never implemented. |



**3. PANIC SURFACES**  
*(All `unwrap`, `expect`, `panic!`, `unreachable!` outside `#[cfg(test)]` – none found.)*  

- **Result:** No panic surfaces in the production code. (All error handling uses `?` or explicit `Err` returns.)



**4. TOP 3 RISKS**  

| Rank | Risk | Why it’s consequential | Concrete remediation (with line reference) |
|------|------|------------------------|--------------------------------------------|
| **1** | **Hash includes the `"hash"` field** (line 4 comment vs. lines 48‑51) | Breaking the proof‑ledger invariant: the hash of a record must be independent of its own hash field. Including it can cause hash collisions, prevent verification, and open a subtle attack vector where a malicious actor can manipulate the stored hash to affect the ledger’s integrity. | Modify `hash_record` to temporarily remove the `"hash"` key before canonicalising. Example: <br>```rust\npub fn hash_record(v: &Value) -> Result<String, String> {\n    use sha2::{Digest, Sha256};\n    let mut v_clone = v.clone();\n    if let Value::Object(ref mut map) = v_clone {\n        map.remove(\"hash\");\n    }\n    let c = canonical(&v_clone)?;\n    Ok(Sha256::digest(c.as_bytes()).iter().map(|b| format!(\"{:02x}\", b)).collect())\n}\n``` |
| **2** | **Missing schema‑version enforcement** (l
