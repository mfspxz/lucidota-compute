# Burn execution exec-2d565618ae06

- ts: 2026-10-08T20:30:23Z
- lane: nvidia
- task_id: task-6efc373fde94
- kind: audit_rs (round 3)
- objective: audit cjson.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 30904e1f8820847b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22949
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2d565618ae06"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2d565618ae06.txt

## Output excerpt

**PUBLIC API TABLE**

| Pub Item | Contract (inputs → outputs, invariants) |
|----------|------------------------------------------|
| `pub fn canonical(v: &Value) -> Result<String, String>` | **Input:** any `serde_json::Value`. **Output:** `Ok(String)` containing the CANON‑encoded JSON (UTF‑8, object‑top‑level, keys sorted lexicographically, no insignificant whitespace, numbers only as integers) or `Err(String)` describing why the value is invalid (non‑object top‑level, presence of a float). **Invariant:** top‑level must be a JSON object; no float values permitted. |
| `pub fn hash_record(v: &Value) -> Result<String, String>` | **Input:** any `serde_json::Value`. **Output:** `Ok(String)` – lower‑case hex SHA‑256 digest of the canonical bytes produced by `canonical(v)`. **Err** propagates any error from `canonical`. **Invariant:** same as `canonical`; the digest is deterministic for equivalent inputs. |

**EVIDENCE VIOLATIONS** (claims in comments or doc‑strings lacking verification)

- **Lines 1‑3 (block comment):** Claims “sorted object keys”, “schema version always present”, and “hash(record) = SHA‑256(canonical bytes of record without its 'hash' field)”.  
  - No code sorts keys (see lines 7‑10, 20‑23).  
  - No check for a schema‑version field.  
  - `hash_record` hashes the full canonical output; it does **not** strip a `"hash"` field before digesting.  
- **Line 44 (doc comment on `hash_record`):** States “sha256 hex of the canonical bytes” – correct, but the comment in the block above adds the “without its 'hash' field” qualifier that is not implemented, creating an unverified claim.

**PANIC SURFACES** (unwrap/expect/panic!/unreachable! outside `#[cfg(test)]`)

- None. All fallible operations use `?` or `map_err`; the only `unwrap` calls appear in the test module.

**TOP 3 RISKS**

| Risk | Why it matters | Concrete remediation |
|------|----------------|----------------------|
| **1. Keys not sorted** (lines 7‑10, 20‑23) | Canonical JSON requires deterministic key order; without sorting, identical logical records can produce different byte strings, breaking hash stability and ledger consistency. | Before inserting into the new `Map`, collect the keys, sort them (`let mut keys: Vec<_> = m.keys().collect(); keys.sort_unstable();`),
