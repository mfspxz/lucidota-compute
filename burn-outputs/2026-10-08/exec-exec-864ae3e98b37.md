# Burn execution exec-864ae3e98b37

- ts: 2026-10-08T20:57:42Z
- lane: nvidia
- task_id: task-28a7dedc9762
- kind: cross_review (round 11)
- objective: cross-file contract agreement: audit.rs vs canon.rs
- task_class: reasoning value: 0.7
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b5d7818f95de9b64
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23430
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-864ae3e98b37"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-864ae3e98b37.txt

## Output excerpt

**MISMATCHES BETWEEN `audit.rs` AND `canon.rs`**

| # | Area | `audit.rs` (file + line) | `canon.rs` (file + line) | Description of mismatch | Severity | Which side should change |
|---|------|--------------------------|--------------------------|--------------------------|----------|--------------------------|
| 1 | **Error‑handling style** | `integrity` & `semantics` return `()` and mutate a `Report` (≈ ln 30‑55, ln 70‑115) | `canonical`, `canonical_any`, `hash_record` return `Result<String,String>` (≈ ln 12, ln 20, ln 28) | Audit functions collect many errors in a `Report`; canon functions return a single error string. The two modules use different error‑propagation mechanisms. | Medium | **Change `canon.rs`** to match the audit style: make its public functions take `&mut Report` and return `()`, pushing any error onto `Report.failures`. This lets both modules accumulate multiple validation problems in the same way. |
| 2 | **Envelope assumption – input type** | Expects `&[Map<String, Value>]` (each entry already a JSON object) – see `integrity` signature (ln 30) and the loop that indexes into `e`. | Expects a raw `serde_json::Value` (any JSON) – see `canonical` signature (ln 12) and the match on `v`. | Audit assumes the caller has already parsed and validated that each ledger entry is an object; canon works on arbitrary JSON values (objects, arrays, primitives). | Low | **Change `audit.rs`** (if we want a uniform envelope) to accept `&[Value]` and internally convert each `Value::Object` to a `Map<String,Value>`, returning an error for non‑object entries. This makes the input contract explicit and mirrors canon’s flexibility. |
| 3 | **Canonical‑form guarantee** | Audit’s comment (ln 45‑48) says the canonical‑form check is “implied by hash verification … nothing further needed.” No explicit sorting of map keys is performed. | `canonical` explicitly rebuilds a `Map<String,Value>` (which is a `BTreeMap`) and therefore guarantees lexicographically‑sorted keys and compact separators (ln 13‑22). | Audit relies on the ledger’s hash verification to enforce canonical ordering; canon enforces it directly. If the ledger ever stopped checking canonical bytes, audit would silently accept non‑canonical JSON. | Medium | **Change `audit.rs`** to call `canonical` (or `canonical_any`) on each entry before hash verification and compare the resulting bytes to the stored `hash` field. This removes reliance on the ledger’s internal implementation and makes the canonical guarantee explicit. |
| 4 | **Error‑message prefix convention** | Errors are prefixed with the phase name, e.g. `"integrity: line …"` (ln 38, ln 42) or `"semantics: line …"` (ln 78, ln 84). | Errors are plain strings, e.g. `"canonical: top-level must be an object"` (ln 15) or `"canonical: floats are not permitted …"` (ln 24). | The two modules use different formatting for error messages, which complicates downstream aggregation or display. | Low | **Change `canon.rs`** to prepend the function name 
