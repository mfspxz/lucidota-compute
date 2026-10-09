# Burn execution exec-2ffa5dcc08a4

- ts: 2026-10-08T20:28:30Z
- lane: nvidia
- task_id: task-662a60ee69ce
- kind: cross_review (round 2)
- objective: cross-file contract agreement: audit.rs vs canon.rs
- task_class: reasoning value: 0.7
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 42e9c5d5554b8be3
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21568
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2ffa5dcc08a4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2ffa5dcc08a4.txt

## Output excerpt

**MISMATCHES BETWEEN `audit.rs` AND `canon.rs`**

| # | Area | `audit.rs` (file + line) | `canon.rs` (file + line) | Description | Severity | Who should change |
|---|------|--------------------------|--------------------------|-------------|----------|-------------------|
| 1 | **Error‑handling style** | `audit.rs` – `fn integrity(...) -> ()` (≈ ln 30) <br>`audit.rs` – `fn semantics(...) -> ()` (≈ ln 55) | `canon.rs` – `fn canonical(...) -> Result<String,String>` (≈ ln 13) <br>`canon.rs` – `fn canonical_any(...) -> Result<String,String>` (≈ ln 22) <br>`canon.rs` – `fn hash_record(...) -> Result<String,String>` (≈ ln 31) | Audit functions **accumulate** errors in a mutable `Report` and return `()`. Canon functions **propagate** errors via `Result<String,String>`. The two crates use different error‑reporting contracts. | Medium (API inconsistency) | **audit.rs** – change the two validation functions to return `Result<(), Vec<String>>` (or a custom error type) so callers can treat failures uniformly with the canon layer. |
| 2 | **Envelope assumption (input type)** | `audit.rs` – `integrity(entries: &[Map<String,Value>], …)` (≈ ln 30) <br>`audit.rs` – `semantics(entries: &[Map<String,Value>], …)` (≈ ln 55) | `canon.rs` – `canonical(v: &Value) -> …` (≈ ln 13) <br>`canon.rs` – `canonical_any(v: &Value) -> …` (≈ ln 22) <br>`canon.rs` – `hash_record(v: &Value) -> …` (≈ ln 31) | Audit expects **already‑parsed JSON objects** (`Map<String,Value>`). Canon works on the raw `serde_json::Value` type and can handle any JSON (objects, arrays, primitives). This creates a mismatch in what each layer assumes about the shape of data it receives. | Low (layer‑contract mismatch) | **canon.rs** – add a thin wrapper `fn canonical_object(v: &Value) -> Result<String,String>` that asserts `v.is_object()` and delegates to the existing `canonical`. Keep the generic functions for internal use (e.g., proof‑bundle hashing) but expose the object‑only variant as the public contract that audit layers will call. |
| 3 | **Side‑effect contract (checked counter)** | `audit.rs` – `rep.checked += …` inside both `integrity` (≈ ln 33) and `semantics` (≈ ln 58) | No equivalent counter in any canon function. | Audit functions **mutate** the `Report` to track how many items were inspected; canon functions are pure and have no such metric. | Low (unused metric) | **audit.rs** – keep the counter (it is useful for callers) **or** drop it if the metric is not needed elsewhere. No change required in canon.rs. |
| 4 | **Error‑message prefix convention** | Failures are prefixed with the validation stage, e.g. `"integrity: …"` (≈ ln 38) and `"semantics: …"` (≈ ln 62). | Errors are raw strings from `serde_json` or custom messages like `"canonical: top-level must be an object"` (≈ ln 16) – no consistent stage prefix. | Inconsistent prefixing makes it harder for callers to parse or filter errors automatically. | Low (UX/logging) | **canon.rs** – prepend a stage identifier to all error strings, e.g. `
