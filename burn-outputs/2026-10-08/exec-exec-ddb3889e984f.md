# Burn execution exec-ddb3889e984f

- ts: 2026-10-08T20:42:49Z
- lane: nvidia
- task_id: task-96e21ae7a341
- kind: audit_rs (round 7)
- objective: audit probe.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 33cfc6cd6ac8ed95
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16260
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ddb3889e984f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ddb3889e984f.txt

## Output excerpt

**PUBLIC API TABLE**  
| Item | Signature | Contract (inputs → outputs, invariants) |
|------|-----------|------------------------------------------|
| `pub enum ProbeDef` | – | Represents a probe declaration; variants correspond to supported probe kinds (`Command`, `Http`, `Shell`, `File`, `UnixSocket`, `Contract`). No runtime invariants; all fields are owned strings/vecs. |
| `pub struct ProbeOutcome` | – | Holds result of a probe execution: `result` (`"pass"|"fail"|"error"|"timeout"`), `exit_code`, digests of stdout/stderr, and elapsed ms. All fields are public; no invariants enforced by type. |
| `pub fn parse(v: &Value) -> Result<ProbeDef, String>` | `v` → `ProbeDef` or error string | Validates a JSON probe descriptor; returns the typed `ProbeDef` on success. Requires `v` to be an object with a `"kind"` field; each kind has specific required fields (see match arms). Returns `Err` with descriptive message on any missing/invalid field. |
| `pub fn to_value(d: &ProbeDef) -> Value` | `d` → `serde_json::Value` | Serializes a `ProbeDef` back to its canonical JSON representation. Preserves all fields; for kinds with optional sub‑fields (`expect`) only present fields are emitted. No loss of information. |

---

**EVIDENCE VIOLATIONS** (places where a claim could be recorded as PROVEN without an explicit evidence path)  

| Location | Issue | Line (approx.) |
|----------|-------|----------------|
| `parse` – `Command` arm | Accepts any non‑empty `exec` array without checking that the first element exists on the filesystem or is executable; the claim “probe is runnable” would lack evidence. | 31‑38 |
| `parse` – `Http` arm | Derives `expect_status` from nested `"expect.status"` but does not verify that the status code is a valid HTTP range (100‑599); a claim “expected status satisfied” could be recorded without validating the range. | 55‑60 |
| `parse` – `File` arm | Accepts `expect_hash` as a raw string without validating hex length/character set; a claim “hash matches” could be recorded despite malformed hash input. | 78‑81 |
| `parse` – `UnixSocket` arm | Accepts `send` and `expect_contains` strings without limiting length; a claim “socket interaction succeeded” could be recorded while the data may be truncated or cause DoS. | 94‑99 |
| `parse` – `Contract` arm | Clones `serde_json::Value` objects into the `expect` vector without checking that the values are JSON‑serializable primitives; a claim “field equals expected value” could be recorded for non‑primitive values that cannot be compared reliably. | 108‑115 |
| `to_value` – `Http` arm | Builds the `"expect"` map but omits the original `"method"` and `"url"` fields from the nested map; a downstream verifier might assume the nested map contains the full request description, leading to missing evidence. | 124‑132 |

---

**PANIC SURFACES** (unwrap/expect/panic!/unreachable! outside `#[cfg(test)]`)  

*No occurrences found in the provided source.* All fallible operations use `?`, `unwrap_or`, or exp
