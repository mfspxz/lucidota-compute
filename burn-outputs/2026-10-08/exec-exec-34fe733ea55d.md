# Burn execution exec-34fe733ea55d

- ts: 2026-10-08T20:51:35Z
- lane: nvidia
- task_id: task-19034d10328d
- kind: audit_rs (round 10)
- objective: audit canon.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 456216e9bb8c9f7f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17550
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-34fe733ea55d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-34fe733ea55d.txt

## Output excerpt

**INTERNAL REASONING (≤300 tokens)**  
Reviewed the file for API contracts, evidence gaps, panic sources, and top risks. No unwraps/panics outside tests. Identified missing enforcement of schema version, duplicate‑key claim, and reliance on float detection as the weakest points.

---

### 1. PUBLIC API TABLE
| Symbol | Contract (inputs → outputs, invariants) |
|--------|------------------------------------------|
| `pub fn canonical(v: &Value) -> Result<String, String>` | Input: any JSON `Value`. Output: compact UTF‑8 string of the value **if** it is an object; otherwise error. Guarantees: top‑level object, keys sorted lexicographically, no whitespace, numbers only as integers, no duplicate keys (by reconstruction). |
| `pub fn canonical_any(v: &Value) -> Result<String, String>` | Input: any JSON `Value`. Output: compact UTF‑8 string of the value after recursively sorting object keys and preserving arrays. Guarantees: same as `canonical` but accepts any JSON type as root. |
| `pub fn hash_record(v: &Value) -> Result<String, String>` | Input: any JSON `Value`. Output: hex‑encoded SHA‑256 of the canonical bytes (via `canonical`). Guarantees: deterministic hash for structurally equal inputs; error if `canonical` fails. |

---

### 2. EVIDENCE VIOLATIONS  
| Location | Claim (from comments/doc) | Missing evidence / why unproven |
|----------|---------------------------|---------------------------------|
| Comment top‑of‑file: “schema version always present” | No code checks for a `schema_version` field. | Line 1‑13: no validation; a record lacking the field would still pass `canonical`. |
| Comment: “no duplicate keys (parser rejects)” | Relies on JSON parser to reject duplicates, but `serde_json` silently keeps the last duplicate. | Line 27‑30: `canonical` rebuilds a `Map` from the parsed object; duplicates are collapsed, not detected. |
| Comment: “integers only for numbers in our schema (no float formatting ambiguity)” | Float rejection uses `n.is_f64()`. This rejects numbers stored as `f64` (e.g., `1.0`) but accepts very large integers that fit in `u64`/`i64`. No proof that schema limits numbers to a specific range. | Line 44‑48: only checks `is_f64`; no range or schema‑based validation. |

---

### 3. PANIC SURFACES  
No `unwrap`, `expect`, `panic!`, or `unreachable!` appear outside `#[cfg(test)]`. Hence **none**.

---

### 4. TOP 3 RISKS  
1. **Duplicate‑key silently accepted** – Could allow two different logical records to hash to the same canonical string if an attacker supplies duplicate keys that affect semantics after parsing.  
   *Fix:* During canonicalization, detect duplicates by checking if inserting a key already exists in the `Map`; return an error if so.  
   ```rust
   if sorted.contains_key(k) { return Err("duplicate key".into()); }
   sorted.insert(k.clone(), canonical_value(val)?);
   ```

2. **Missing schema‑version enforcement** – Records without a required version field are considered valid, breaking version‑based compatibil
