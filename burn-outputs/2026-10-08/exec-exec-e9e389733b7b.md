# Burn execution exec-e9e389733b7b

- ts: 2026-10-08T20:48:31Z
- lane: nvidia
- task_id: task-9cb24621421d
- kind: audit_rs (round 9)
- objective: audit canon.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d1c509bb2f53f920
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 28070
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e9e389733b7b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e9e389733b7b.txt

## Output excerpt

**PUBLIC API TABLE**  
- `pub fn canonical(v: &Value) -> Result<String, String>`  
  *Input:* serde_json::Value (must be a JSON object).  
  *Output:* UTF‑8 string with sorted object keys, compact separators, no floats.  
  *Invariant:* Result is the canonical JSON v1 representation of the object.  

- `pub fn canonical_any(v: &Value) -> Result<String, String>`  
  *Input:* Any serde_json::Value.  
  *Output:* Canonical JSON string (objects key‑sorted, compact).  
  *Invariant:* Same byte construction as `canonical` for objects; arrays are processed element‑wise.  

- `pub fn hash_record(v: &Value) -> Result<String, String>`  
  *Input:* serde_json::Value (must be an object).  
  *Output:* Hex‑encoded SHA‑256 of the canonical bytes.  
  *Invariant:* Hash is deterministic over the canonical JSON v1 encoding.  

**EVIDENCE VIOLATIONS** (claims made without verification path)  
- Comment lines 2‑7: UTF‑8, sorted keys, no insignificant whitespace, integers‑only, no duplicate keys, schema version present – none of these properties are asserted or tested in code.  
- Line 9: Comment claims `canonical(v) := serde_json::to_string over BTreeMap‑ordered values`; reliance on `serde_json::to_string` for compact separators and UTF‑8 is assumed but not verified.  
- Line 19 (`sorted.insert(k.clone(), canonical_value(val)?);`) – duplicate‑key claim (“parser rejects”) is violated: inserting into a `Map` silently overwrites earlier entries, so duplicate keys are not detected.  
- No code checks for a schema‑version field; claim “schema version always present” (line 7) lacks evidence.  

**PANIC SURFACES**  
- No `unwrap`, `expect`, `panic!`, or `unreachable!` outside `#[cfg(test)]`. Severity: N/A.  

**TOP 3 RISKS**  
1. **Silent duplicate‑key collapse** – Input objects with duplicate keys produce a different canonical form, causing hash mismatches and potential ledger inconsistency.  
   *Remediation:* Before inserting, check `if sorted.contains_key(k) { return Err("duplicate key".into()); }`.  

2. **Missing schema‑version validation** – Records lacking the required version field are accepted, breaking the “schema version always present” guarantee.  
   *Remediation:* In `canonical`, after confirming the top‑level is an object, ensure it contains a key (e.g., `"schema_version"`) with a non‑null value; return an error otherwise.  

3. **Implicit reliance on serde_json formatting** – If a future version of `serde_json` changes default separators or adds whitespace, the canonical byte string would change silently.  
   *Remediation:* Use `serde_json::ser::Formatter` or `to_string_with` to explicitly specify compact separators (`separators: (",", ":")`) and assert the output contains no whitespace (`!output.contains(char::is_whitespace)`).
