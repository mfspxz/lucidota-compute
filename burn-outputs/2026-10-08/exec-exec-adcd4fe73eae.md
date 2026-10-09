# Burn execution exec-adcd4fe73eae

- ts: 2026-10-08T21:04:49Z
- lane: nvidia
- task_id: task-b181929e09a7
- kind: audit_rs (round 14)
- objective: audit canon.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: da964f4017001ad3
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 26947
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-adcd4fe73eae"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-adcd4fe73eae.txt

## Output excerpt

**PUBLIC API TABLE**  
- `pub fn canonical(v: &Value) -> Result<String, String>` – Input: any JSON `Value`; Output: compact, UTF‑8, key‑sorted JSON string if `v` is an object; Error: non‑object top‑level or internal canonicalization failure. Invariant: returned string is the canonical representation defined by the spec.  
- `pub fn canonical_any(v: &Value) -> Result<String, String>` – Input: any JSON `Value`; Output: compact, UTF‑8, key‑sorted JSON string for any value (objects sorted, arrays preserve order); Error: propagation of `canonical_value` errors. Invariant: output equals `serde_json::to_string` of the fully canonicalized value.  
- `pub fn hash_record(v: &Value) -> Result<String, String>` – Input: any JSON `Value`; Output: hex‑encoded SHA‑256 of the canonical bytes of `v` (requires object top‑level); Error: propagation of `canonical` errors. Invariant: hash is deterministic over the canonical byte string.

**EVIDENCE VIOLATIONS** (claims in comments lacking verification)  
- Line 6: “! - no duplicate keys (parser rejects)” – code does not detect or reject duplicate keys; serde_json may silently keep the last duplicate.  
- Line 7: “! - schema version always present” – no check for a schema‑version field in the object.  
- Line 10: “! Any record hashed by PL is hashed over this exact byte string.” – no test or assertion that `hash_record` actually hashes the exact canonical bytes produced by `canonical`.

**PANIC SURFACES**  
- None: no `unwrap`, `expect`, `panic!`, or `unreachable!` outside `#[cfg(test)]`.

**TOP 3 RISKS**  
1. **Missing schema‑version enforcement** – records without a required version are accepted, violating the spec.  
   *Remediation:* In `canonical`, after confirming the object, verify that it contains a key `"schema_version"` (or whatever the spec defines) and return an error if absent.  
2. **Duplicate
