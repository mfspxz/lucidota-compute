# Burn execution exec-fb696479b793

- ts: 2026-10-08T20:49:41Z
- lane: nvidia
- task_id: task-195ef9d56f69
- kind: audit_rs (round 9)
- objective: audit cjson.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8e45a050eb09f9a8
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17187
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fb696479b793"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fb696479b793.txt

## Output excerpt

**PUBLIC API TABLE**

| Symbol | Type | Contract (inputs → outputs, invariants) |
|--------|------|------------------------------------------|
| `pub fn canonical(v: &Value) -> Result<String, String>` | function | **Input:** `serde_json::Value` that must represent a JSON object (top‑level). **Output:** canonical JSON string – UTF‑8, object keys lexicographically sorted, no insignificant whitespace, numbers only as integers. **Invariant:** Returns `Err` if the top‑level is not an object or any number is a float; on success the string is valid UTF‑8 and conforms to the CANON rules. |
| `pub fn hash_record(v: &Value) -> Result<String, String>` | function | **Input:** any `serde_json::Value`. **Output:** hex‑encoded SHA‑256 (64 lower‑case characters) of the canonical bytes of the record. **Invariant:** Returns `Err` if canonicalization fails; otherwise the output is a deterministic hash of the canonical representation. |

---

**EVIDENCE VIOLATIONS**  
*(Places where a claim in comments or documentation is made without a corresponding proof/check in the code.)*

| Line | Claim / Comment | Why it is unverified (evidence missing) |
|------|-----------------|------------------------------------------|
| 2    | `//! hash(record) = SHA-256(canonical bytes of record without its "hash" field).` | `hash_record` (line 38) hashes the **entire** canonical bytes, including a `"hash"` field if present. No code removes that field before hashing. |
| 3    | `//! … schema version always present.` | No validation that a `"schema_version"` (or any version) field exists; the function accepts objects lacking it. |
| 38   | `let c = canonical(v)?;` (used in `hash_record`) | Implicitly assumes the canonical form is the correct input to the hash, contradicting the claim on line 2 that the `"hash"` field must be omitted. |

---

**PANIC SURFACES**  
*No `unwrap`, `expect`, `panic!`, or `unreachable!` appear outside `#[cfg(test)]`. Hence there are zero panic surfaces to report.*

---

**TOP 3 RISKS**

| Rank | Risk | Consequence | Concrete Remediation (with line reference) |
|------|------|-------------|--------------------------------------------|
| 1 | **Hash includes `"hash"` field** (violates spec, line 2 vs. line 38) | Produces incorrect hashes; downstream verification will fail. | In `hash_record`, strip the `"hash"` field before canonicalization: <br>```rust\nlet mut v_no_hash = v.clone();\nif let Value::Object(ref mut m) = v_no_hash {\n    m.remove(\"hash\");\n}\nlet c = canonical(&v_no_hash)?;\n``` |
| 2 | **Missing schema‑version check** (line 3 claim) | Records without a required version are accepted, breaking any protocol that relies on the version field. | Add a guard in `canonical` (or `hash_record`): <br>```rust\nif let Value::Object(m) = v {\n    if !m.contains_key(\"schema_version\") {\n        return Err(\"missing schema_version\".into());\n    }\n}\n``` placed after the top‑level object check (around line 12). |
| 3 | **Deep recursion in `canonical_value`*
