# Burn execution exec-47308ab4a27a

- ts: 2026-10-08T20:54:51Z
- lane: nvidia
- task_id: task-3439673fb668
- kind: audit_rs (round 11)
- objective: audit canon.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 220ab1ad5739ecf9
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19715
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-47308ab4a27a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-47308ab4a27a.txt

## Output excerpt

**INTERNAL REASONING (≈120 tokens)**  
Reviewed the file for API contracts, missing evidence paths, panics, and risks. Noted missing schema‑version enforcement, duplicate‑key silence, unbounded recursion, and lack of tests for `canonical_any` and integer‑only guarantee. No runtime panics outside tests. Prepared tables and remediation steps.

---

### 1. PUBLIC API TABLE  
| Symbol | Type | Contract (inputs → outputs, invariants) |
|--------|------|------------------------------------------|
| `fn canonical(v: &Value) -> Result<String, String>` | pub fn | Takes any JSON `Value`; returns compact, UTF‑8, key‑sorted JSON string **iff** `v` is an object; otherwise error. Guarantees sorted object keys, no whitespace, integers‑only numbers. |
| `fn canonical_any(v: &Value) -> Result<String, String>` | pub fn | Takes any JSON `Value`; returns compact, UTF‑8 JSON string with **all** object keys sorted (arrays preserve order). Error if conversion fails or a float is encountered. |
| `fn hash_record(v: &Value) -> Result<String, String>` | pub fn | Takes any JSON `Value`; returns hex‑encoded SHA‑256 of the canonical bytes (as produced by `canonical`). Errors propagate from `canonical`. |
| (no `pub struct` definitions) | – | – |

---

### 2. EVIDENCE VIOLATIONS  
| Location (line) | Claim in comment / docstring | Missing evidence path |
|-----------------|------------------------------|-----------------------|
| 9‑13 (comment) | “schema version always present” | No code checks for a schema‑version field; no test asserts its presence. |
| 24‑30 (`canonical_any`) | “Used for hashing arrays (proof bundles). Same byte construction as `canonical` for objects.” | No test verifies that `canonical_any` produces identical byte output for an array as manually sorting its elements and calling `canonical` on each. |
| 38‑55 (`canonical_value`) | “integers only for numbers in our schema (no float formatting ambiguity)” | Only rejects `f64`; accepts `i64`/`u64` but does **not** verify that numbers are integral (e.g., `Value::Number` from a string “4.0” is still an integer? Actually serde_json parses “4.0” as `Number::F64`, so caught; but no test for large integer overflow). |
| 58‑62 (`hash_record`) | “Any record hashed by PL is hashed over this exact byte string.” | No test shows that two semantically equal JSON values with different whitespace/order produce the same hash. |
| 71‑73 (test `keys_sorted_no_whitespace`) | Tests sorting & whitespace only. | Missing test for duplicate‑key handling (should error, but currently silently deduplicates). |
| 75‑77 (test `floats_rejected`) | Tests float rejection. | Missing test for non‑float numeric strings that become `Number::U64`/`I64` but are not integral in schema (e.g., bigint beyond i64 range). |

---

### 3. PANIC SURFACES  
| Location | Kind | Severity | Fix (one line) |
|----------|------|----------|----------------|
| **None** outside `#[cfg(test)]` | – | – | – |

*(All `unwrap`/`expect` calls appear only in tests.)*

-
