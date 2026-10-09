# Burn execution exec-44057edf6079

- ts: 2026-10-08T20:19:25Z
- lane: nvidia
- task_id: task-1e8d058593da
- kind: audit_rs (round 0)
- objective: audit canon.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f02fabd1c57f6232
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25180
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-44057edf6079"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-44057edf6079.txt

## Output excerpt

**PUBLIC API TABLE**  
| Pub Item | Signature | Contract (inputs → outputs, invariants) |
|----------|-----------|------------------------------------------|
| `canonical` | `pub fn canonical(v: &Value) -> Result<String, String>` | **Input:** any `serde_json::Value`. **Output:** `Ok(String)` containing the UTF‑8, compact, key‑sorted JSON representation of `v` **iff** `v` is a JSON object; otherwise `Err(String)`. **Invariant:** returned string has no insignificant whitespace, object keys are lexicographically sorted, and all numbers are integers (no floats). |
| `canonical_any` | `pub fn canonical_any(v: &Value) -> Result<String, String>` | **Input:** any `serde_json::Value`. **Output:** `Ok(String)` with the same compact, key‑sorted byte sequence as `canonical` for objects, but works for any JSON value (arrays, scalars, etc.). **Invariant:** output is the canonical bytes of `v` (object keys sorted, no whitespace, integers only). |
| `hash_record` | `pub fn hash_record(v: &Value) -> Result<String, String>` | **Input:** any `serde_json::Value`. **Output:** `Ok(String)` containing the lowercase hex SHA‑256 digest of the canonical bytes of `v` (as produced by `canonical`). **Invariant:** on error propagates the `canonical` error; digest is deterministic for equivalent inputs. |

---

**EVIDENCE VIOLATIONS** (comments that assert a property without a corresponding test or proof path)  

| Line | Claim / Comment | Why it lacks evidence |
|------|-----------------|-----------------------|
| 9 | `//! canonical(v) := serde_json::to_string over BTreeMap-ordered values.` | No test verifies that the output equals `serde_json::to_string` on a *re‑built* `BTreeMap` for all possible inputs; only one nested case is tested. |
| 10 | `//! Any record hashed by PL is hashed over this exact byte string.` | No test shows that `hash_record` hashes **exactly** the byte string returned by `canonical`; the test only checks stability. |
| 28‑29 | `/// Used for hashing arrays (proof bundles). Same byte construction as \`canonical\` for objects.` | No test confirms that `canonical_any` produces identical bytes for an
