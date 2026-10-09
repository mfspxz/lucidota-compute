# Burn execution exec-4be87843fb26

- ts: 2026-10-08T20:22:37Z
- lane: nvidia
- task_id: task-5dc852d78197
- kind: audit_rs (round 1)
- objective: audit canon.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 985cdceb04584c7e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23953
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4be87843fb26"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4be87843fb26.txt

## Output excerpt

**PUBLIC API TABLE**
| Pub Item | Contract (inputs → outputs, invariants) |
|----------|------------------------------------------|
| `pub fn canonical(v: &Value) -> Result<String, String>` | Takes a JSON `Value`; returns its canonical UTF‑8 string (sorted object keys, compact, no whitespace) iff `v` is an object; otherwise returns an error message. |
| `pub fn canonical_any(v: &Value) -> Result<String, String>` | Takes any JSON `Value`; returns the canonical UTF‑8 string of that value (objects key‑sorted, arrays elements canonicalised, numbers as integers only). |
| `pub fn hash_record(v: &Value) -> Result<String, String>` | Takes a JSON `Value`; returns the hex‑encoded SHA‑256 digest of `canonical(v)`. Propagates any error from `canonical`. |

---

**EVIDENCE VIOLATIONS** (places where a claim in the comments lacks a verification path in the code)

| Line | Claim (from comment) | Why it lacks evidence |
|------|----------------------|-----------------------|
| 3    | “object keys sorted (serde_json::Map is BTreeMap‑backed: sorted by default)” | The comment assumes sorting comes from the map type, but the function rebuilds a new `Map`; no explicit proof that the rebuild guarantees sorting for all inputs (though it does, the claim is not tied to code). |
| 4    | “no insignificant whitespace (compact separators)” | Relies on `serde_json::to_string` being compact; no assertion or test that verifies the output contains no whitespace for all possible inputs. |
| 5    | “integers only for numbers in our schema (no float formatting ambiguity)” | Only rejects `n.is_f64()`; large integers that exceed `i64/u64` range are stored as `f64` and will be rejected, violating the “integers only” intent. |
| 6    | “no duplicate keys (parser rejects)” | The code never parses JSON; it only serializes. No duplicate‑key detection is performed, so the claim is unverified. |
| 7    | “schema version always present” | No check for a schema version field exists anywhere in the module. |

---

**PANIC SURFACES** (unwrap
