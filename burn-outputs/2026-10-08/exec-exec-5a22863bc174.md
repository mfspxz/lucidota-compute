# Burn execution exec-5a22863bc174

- ts: 2026-10-08T20:56:23Z
- lane: nvidia
- task_id: task-9e082c6366f5
- kind: audit_rs (round 11)
- objective: audit cjson.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9760e0d906583f80
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27966
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5a22863bc174"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5a22863bc174.txt

## Output excerpt

**PUBLIC API TABLE**  
| Symbol | Kind | Contract (inputs → outputs, invariants) |
|--------|------|------------------------------------------|
| `canonical` | `pub fn` | `&Value → Result<String, String>` – returns UTF‑8 canonical JSON (sorted keys, no whitespace, integers‑only) if `v` is a JSON object; otherwise error. |
| `hash_record` | `pub fn` | `&Value → Result<String, String>` – returns hex SHA‑256 of the canonical bytes of `v` (as produced by `canonical`). |

**EVIDENCE VIOLATIONS**  
- **Line 27‑30**: The comment claims `hash(record) = SHA‑256(canonical bytes of record without its "hash" field)`, but `hash_record` hashes the *entire* canonical string, including any `"hash"` field. No evidence (test or code) shows the field is excluded.  
- **Line 9‑23**: No test verifies that the function rejects non‑integer numbers that are still represented as `i64`/`u64` (e.g., `1e2` serialized as a float is caught, but a large integer that exceeds `i64` range and is stored as `u64` is accepted – spec permits it, yet no evidence shows this case was considered).  
- **Line 9‑23**: No test for deeply nested structures that could cause stack overflow via recursion in `canonical_value`.  

**PANIC SURFACES**  
*None* – there are no `unwrap`, `expect`, `panic!`, or `unreachable!` outside `#[cfg(test)]`.

**TOP 3 RISKS & REMEDIATION**  
| # | Risk | Concrete Remediation |
|---|------|----------------------|
| 1 | **Hash includes forbidden field** – violates spec and could break downstream verification. | Change `hash_record` to strip a `"hash"` key before hashing: <br>`let mut v_no_hash = v.clone(); if let Value::Object(ref mut m) = v_no_hash { m.remove("hash"); } let c = canonical(&v_no_hash)?;` |
| 2 | **Unbounded recursion depth** – malicious or accidental deep nesting can overflow the stack. | Add a depth counter to `canonical_value`; return an error when depth > MAX_DEPTH (e.g., 1024). |
| 3 | **Insufficient test coverage** – missing evidence for edge cases (negative ints, zero, large ints, empty objects, arrays inside objects). | Add deterministic unit tests covering: <br>• empty object `{}` <br>• negative integer `{-5}` <br>• zero `{0}` <br>• large unsigned integer `{18446744073709551615}` <br>• nested object/array mix `{"a":[1,{"b":2}],"c":{}}` <br>• verify hash excludes `"hash"` field. |

**DETERMINISTIC CI CHECKS (smallest, non‑LLM)**  
1. **Hash‑field check** – add a test that builds `json!({"hash":"deadbeef","x":1})`, computes `hash_record`, then computes the hash of the canonical string *after* removing the `"hash"` key and asserts equality.  
2. **Recursion‑depth check** – add a test that creates a nested object of depth 2000 (e.g., via loop) and asserts `canonical(&v)` returns an error (or at least does not panic).  
3. **Edge‑case canonical checks** – add a test suite with the five literal JSON values listed above and assert that `canonical` succeeds and the output matches a pre‑computed canonical string (computed once offline).  

These che
