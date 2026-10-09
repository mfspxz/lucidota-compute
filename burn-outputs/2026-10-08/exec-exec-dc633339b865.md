# Burn execution exec-dc633339b865

- ts: 2026-10-08T21:12:14Z
- lane: nvidia
- task_id: task-1f81fcf856d4
- kind: audit_rs (round 16)
- objective: audit probe.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 454e1e5044c1f625
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17759
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-dc633339b865"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-dc633339b865.txt

## Output excerpt

**PUBLIC API TABLE**

| Item | Signature | Contract (inputs → outputs, invariants) |
|------|-----------|------------------------------------------|
| `pub struct ProbeOutcome` | `pub struct ProbeOutcome { pub result: &'static str, pub exit_code: i32, pub stdout_digest: String, pub stderr_digest: String, pub duration_ms: u64 }` | Input: none (constructed by caller). Output: a value whose `result` must be one of the literals `"pass"`, `"fail"`, `"error"`, `"timeout"`; `duration_ms` ≥ 0; digests are hex strings. |
| `pub fn host_of(url: &str) -> Option<String>` | Extracts the hostname (port‑stripped) from a URL; returns `None` if URL lacks `://` or host. |
| `pub fn proxy_for(url: &str) -> Option<ureq::Proxy>` | Reads `http_proxy`/`https_proxy` (case‑insensitive) and `no_proxy`/`NO_PROXY`; returns `Some(proxy)` if a proxy should be used, otherwise `None`. Invariant: respects `no_proxy` suffix/sub‑domain matching. |
| `pub fn sha(s: &str) -> String` | Returns the lower‑case hex SHA‑256 of `s`. No failure; output length = 64 chars. |
| `pub fn parse(v: &Value) -> Result<ProbeDef, String>` | Validates a JSON probe description; on success returns the corresponding `ProbeDef` variant; on error returns a descriptive `String`. Invariant: all required fields present and correctly typed. |
| `pub fn to_value(d: &ProbeDef) -> Value` | Serialises a `ProbeDef` back to the canonical JSON representation used in the ledger; round‑trip `parse(to_value(d))` yields `Ok(d)` for any valid `d`. |

---

**EVIDENCE VIOLATIONS** (places where a claim could be recorded as PROVEN/verified without an explicit evidence path)

| Line | Issue |
|------|-------|
| 23‑26 (`pub struct ProbeOutcome`) | The `result` field is a `&'static str` that can be set to `"pass"`/`"fail"` etc. without any attached proof (e.g., no hash of command output, no attestation). Recording a probe outcome as PROVEN relies solely on this string. |
| 84‑86 (`fn sha`) | The function returns a hash but the caller is not required to store the hash alongside the data it hashes; a later verifier could accept the hash without seeing the original input, breaking evidence linkage. |
| 115‑120 (`parse` → `Contract` branch) | The `expect` vector stores raw `serde_json::Value` clones; no evidence that the values were actually read from the referenced JSON file at probe time. A contract probe could be marked PROVEN without ever loading the file. |

---

**PANIC SURFACES** (unwrap/expect/panic!/unreachable! outside `#[cfg(test)]`)

*None found.* All fallible operations use `?` or return `Option/Result`; no `unwrap`, `expect`, `panic!`, or `unreachable!` appear in the provided source.

---

**TOP 3 RISKS**

| Rank | Risk | Concrete Remediation |
|------|------|----------------------|
| 1 | **Unverified outcome strings** – `ProbeOutcome.result` can be set to `"pass"` without cryptographic evidence, allowing false PROVEN records. | Change `result` to a struct containing a proof artifact (e.g., `proof: Option<String>` whe
