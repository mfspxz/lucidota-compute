# Burn execution exec-4d1fdf076adf

- ts: 2026-10-08T21:06:12Z
- lane: nvidia
- task_id: task-b7584c2834c4
- kind: audit_rs (round 14)
- objective: audit cjson.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d05f7df32b57f56b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27279
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4d1fdf076adf"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4d1fdf076adf.txt

## Output excerpt

**PUBLIC API TABLE**  
| Symbol | Type | Contract (inputs → outputs, invariants) |
|--------|------|------------------------------------------|
| `pub fn canonical(v: &Value) -> Result<String, String>` | function | Input: any `serde_json::Value`. Output: compact UTF‑8 JSON string with object keys sorted lexicographically, no insignificant whitespace, only integer numbers. Returns `Err` if top‑level is not an object or a float is encountered. |
| `pub fn hash_record(v: &Value) -> Result<String, String>` | function | Input: any `serde_json::Value`. Output: hex‑encoded SHA‑256 of the canonical bytes **of the whole value** (see Evidence Violations). Returns `Err` if `canonical` fails. |

**EVIDENCE VIOLATIONS** (claims lacking a verification path)  
- Line 4: comment states `hash(record) = SHA‑256(canonical bytes of record without its "hash" field)`, but `hash_record` (lines 48‑51) hashes the canonical bytes **including** any `"hash"` field → no evidence that the field is stripped.  
- Line 2: claim “sorted object keys, no insignificant whitespace” relies on `serde_json::to_string` preserving insertion order (lines 10‑14) – no proof that order is guaranteed or that whitespace is truly absent.  
- Line 2: claim “integers only (no float formatting ambiguity)” is checked only by `n.is_f64()` (lines 36‑41) – no evidence that other non‑integer Number variants (e.g., `NaN`, `Infinity`) are rejected or that integer overflow cannot occur.  
- Line 2: claim “schema version always present” is never verified anywhere in the file.  

**PANIC SURFACES**  
*None* – all `unwrap`/`expect`/`panic!`/`unreachable!` appear only inside `#[cfg(test)]` (lines 61, 70). Severity N/A.

**TOP 3 RISKS**  
1. **Hash includes prohibited field** – the hash diverges from the spec, potentially breaking ledger integrity.  
   *Fix:* Strip the `"hash"` key before canonicalisation in `hash_record`.  
2. **Reliance on serde_json key‑order preservation** – if serde_json changes serialization order, canonical output will diverge, breaking determinism.  
   *Fix:* Serialize the sorted map manually (e.g., build a `String` with `"{` … `}"`) or use a crate that guarantees order (e.g., `indexmap`).  
3. **Incomplete float/NaN rejection** – `is_f64()` rejects only stored‑as‑float numbers; a Number holding `NaN` or `Infinity` would still be accepted as `Ok(v.clone())`, violating the integer‑only rule.  
   *Fix:* Replace the `Number` match with a check that `n.is_i64() || n.is_u64()` and reject otherwise.

**ROUND 3 – DETERMINISTIC CI CHECKS**  
- **Risk 1:** Add a test that inserts a `"hash"` field, computes `hash_record`, and asserts the resulting hash equals the hash of the same object with that field removed.  
- **Risk 2:** Property‑test (e.g., with `proptest`) that generates random objects, runs `canonical`, then verifies the output string is valid JSON, that parsing it yields a map whose keys are in lexicographic order, and that the string contains no spaces, `\n`, `\t`, `\r`.  
- **Risk 
