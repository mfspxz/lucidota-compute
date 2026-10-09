# Burn execution exec-98f9d1c39e0a

- ts: 2026-10-08T21:11:27Z
- lane: nvidia
- task_id: task-c24e7ee36589
- kind: audit_rs (round 16)
- objective: audit canon.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d48a250d03501ab4
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 30014
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-98f9d1c39e0a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-98f9d1c39e0a.txt

## Output excerpt

**PUBLIC API TABLE**  
| Pub Item | Contract (inputs → outputs, invariants) |
|----------|------------------------------------------|
| `pub fn canonical(v: &Value) -> Result<String, String>` | Takes any JSON `Value`; returns a compact UTF‑8 string with **object keys sorted** (BTreeMap) and **no insignificant whitespace**; returns `Err` if the top‑level is not an object or if any nested number is a float. Guarantees the output is the exact byte string that `hash_record` hashes. |
| `pub fn canonical_any(v: &Value) -> Result<String, String>` | Takes any JSON `Value`; returns the canonical bytes of that value (objects key‑sorted, compact, integers‑only). Returns `Err` on the same conditions as `canonical`. Used for hashing arrays/proof bundles. |
| `pub fn hash_record(v: &Value) -> Result<String, String>` | Takes any JSON `Value`; returns a lowercase hex SHA‑256 digest of the canonical bytes produced by `canonical`. Propagates any `Err` from `canonical`. Guarantees deterministic hash for structurally equal JSON. |

---

**EVIDENCE VIOLATIONS** (claims in the header comment lacking a verification path)  

| Claim (from comment) | Missing evidence / line(s) |
|----------------------|----------------------------|
| “schema version always present” | No code checks for a schema‑version field; the function accepts any object. (Canonical fn – lines 4‑15) |
| “no duplicate keys (parser rejects)” | `serde_json::Map` (BTreeMap) silently keeps the **last** value for duplicate keys; the parser does **not** reject them. (Canonical fn – line 9 insertion) |
| “integers only for numbers in our schema” – while floats are rejected, the claim that *all* numbers are integers is not verified for numbers that exceed i64/u64 range but are still stored as `Number::U64` (still integer, but the comment implies a stricter schema). No explicit schema validation. (can
