# Burn execution exec-7d3f5d1c6f66

- ts: 2026-10-08T20:32:21Z
- lane: nvidia
- task_id: task-fa21494daab5
- kind: audit_rs (round 4)
- objective: audit canon.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 45d966f084ee7b44
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 28075
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-7d3f5d1c6f66"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7d3f5d1c6f66.txt

## Output excerpt

**PUBLIC API TABLE**  
- `pub fn canonical(v: &Value) -> Result<String, String>` – Input: any JSON `Value`; Output: compact, UTF‑8, key‑sorted JSON string of the object (error if top‑level not an object). Invariant: returned string is the canonical form defined by the spec.  
- `pub fn canonical_any(v: &Value) -> Result<String, String>` – Input: any JSON `Value`; Output: compact, UTF‑8 string where objects have sorted keys (same byte construction as `canonical`). Invariant: result is the canonical encoding of the whole value, usable for hashing arrays.  
- `pub fn hash_record(v: &Value) -> Result<String, String>` – Input: any JSON `Value`; Output: hex‑encoded SHA‑256 of the canonical bytes of `v` (error if `v` not an object). Invariant: hash is deterministic over the canonical representation.

**EVIDENCE VIOLATIONS** (comments that assert a property without a corresponding proof/test)  
- Line 3: claim “object keys sorted (serde_json::Map is BTreeMap‑backed: sorted by default)” – no test/verification cited.  
- Line 7: claim “schema version always present” – code never checks for a schema‑version field.  
- Line 10: claim “Any record hashed by PL is hashed over this exact byte string.” – no evidence that `hash_record` always uses `canonical` exclusively (e.g., no test showing equality of hash over canonical bytes vs. alternative encoding).

**PANIC SURFACES**  
*None* – all `unwrap`/`expect`/`panic!`/`unreachable!` occurrences are confined to `#[cfg(test)]` blocks.

**TOP 3 RISKS**  

| Risk | Location | Why it’s consequential | Remediation
