# Burn execution exec-fc27adaf0735

- ts: 2026-10-08T20:25:21Z
- lane: nvidia
- task_id: task-7aa8e4fbca70
- kind: cross_review (round 1)
- objective: cross-file contract agreement: audit.rs vs canon.rs
- task_class: reasoning value: 0.7
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1674ac72b349b0ec
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25721
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fc27adaf0735"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fc27adaf0735.txt

## Output excerpt

**MISMATCHES**

| # | File (approx. line) | Item | Description | Severity | Which side should change |
|---|---------------------|------|-------------|----------|--------------------------|
| 1 | audit.rs ~30 (`integrity`) & ~70 (`semantics`) | **Return type / error handling** | Functions return `()` and record errors only by mutating a `Report` (`Vec<String>`). No `Result` is propagated to the caller. | Medium | Change audit functions to return `Result<(), String>` (or `Result<(), Vec<String>>`) so callers can handle errors explicitly, matching the pattern used in `canon.rs`. |
| 2 | canon.rs ~15 (`canonical`), ~25 (`canonical_any`), ~50 (`hash_record`) | **Return type** | All public functions return `Result<String, String>` (canonical JSON string or error message as `String`). | Low | If audit is changed to return `Result`, the callers can directly use these functions; no change needed in canon. |
| 3 | audit.rs ~30 (`integrity`) & ~70 (`semantics`) | **Parameter envelope** | Expects `&[Map<String, Value>]` – a slice of already‑parsed JSON objects. | Low | No change required; when audit needs to call canon functions it can convert each `Map` to `Value::Object(map)`. |
| 4 | canon.rs ~15 (`canonical`) | **Envelope assumption** | Requires the top‑level `Value` to be an `Object`; otherwise returns `Err("canonical: top‑level must be an object")`. | Low | No change; audit’s `Map` already satisfies this when wrapped as `Value::Object`. |
| 5 | Both files | **Error‑message type** | Both use plain `String` for error messages (`Report.fail` pushes `String`; canon’s `Err` holds `String`). | – | **Agreement** – see below. |

**AGREEMENT**

- **Error‑message type:** Both modules convey errors as ordinary Rust `String`s. `audit.rs` stores them in `Report.failures: Vec<String>` and `canon.rs` returns `Err(String)`. This means error text can be moved between the two layers without loss of information or need for conversion. The test suite in `canon.rs` (`hash_record` stability) and the usage of `Report.fail` in `audit.rs` confirm that the concrete type is identical (`String`). Therefore, the claim “their error types agree” is supported by the evidence above.

**ROUND 2 – ADVERSARIAL RE‑PASS**

*Weakest claim to test:* “Error‑message type agreement shows the modules are compatible.”

*Attack:* Assume audit decides to call `canon::canonical` (or `canonical_any`) on each ledger entry and simply pushes the resulting `Err(msg)` into `Report.failures`. The error string produced by `canon` is generic (e.g., `"canonical: top‑level must be an object"` or `"canonical: floats are not permitted in PL records"`). It **does not contain any line‑number or contextual information** that audit’s own error messages currently provide (see `integrity` and `semantics` where failures are formatted as `format!("integrity: line {} missing {}", ln, k)` or `format!("semantics: line {} empty actor", ln)`). By discarding the line number, audit loses the ability to tell the caller *where*
