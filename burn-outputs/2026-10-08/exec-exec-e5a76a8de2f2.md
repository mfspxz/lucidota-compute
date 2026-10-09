# Burn execution exec-e5a76a8de2f2

- ts: 2026-10-08T20:47:55Z
- lane: nvidia
- task_id: task-47ae4893c799
- kind: cross_review (round 9)
- objective: cross-file contract agreement: audit.rs vs main.rs
- task_class: reasoning value: 0.7
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1132505d45c0d117
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15967
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e5a76a8de2f2"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e5a76a8de2f2.txt

## Output excerpt

**Agreement**

The public‑function contracts, error‑handling style, and envelope assumptions of `audit.rs` and `main.rs` are compatible.  

| Aspect | What `audit.rs` provides | How `main.rs` uses it | Evidence of agreement |
|--------|--------------------------|-----------------------|-----------------------|
| **Entry type** | Functions accept `&[Map<String, Value>]` (the ledger’s raw JSON entries). | `load()` returns `Vec<Map<String, Value>>`; `read_gates` passes `&entries` to `audit::integrity`, `audit::semantics`, and `audit::freshness`. | `fn load() -> Result<Vec<Map<String, Value>>, ExitCode>` → `let entries = match load() { … }` → `audit::integrity(entries, rep);` etc. |
| **Error reporting** | Audit functions never return a `Result`; they mutate an `audit::Report` (`fail`, `warn`, `ok`). | `main.rs` creates an `audit::Report` and passes it by mutable reference to the audit functions (`read_gates`). No attempt is made to treat the audit functions as fallible return values. | `fn read_gates(entries: &[Map<String, Value>], rep: &mut audit::Report) { audit::integrity(entries, rep); … }` |
| **Public function signatures** | `pub fn integrity(entries: &[Map<String, Value>], rep: &mut Report)`<br>`pub fn semantics(entries: &[Map<String, Value>], rep: &mut Report)`<br>`pub fn freshness(entries: &[Map<String, Value>], rep: &mut Report)` (implied by use) | Exactly matching signatures are called from `read_gates`. | Calls in `read_gates` match the signatures above. |
| **Envelope assumptions** | Each entry must contain keys like `"kind"`, `"schema"`, `"prev_hash"`, `"hash"`, `"recorded_at"` (checked in `integrity`) and optionally `"actor"`, `"state"` (checked in `semantics`). | The ledger produced by `ledger::read_strict` (used in `load`) is documented to yield entries with those exact fields; no transformation is performed before handing them to the audit functions. | `load()` → `ledger::read_strict()` → `Vec<Map<String, Value>>` → passed unchanged to audit functions. |
| **Error type propagation** | Auditing errors are collected in `Report.failures`. CLI errors (usage, I/O, ledger read) are represented by `ExitCode` in `main.rs`. | The two layers are separated: audit functions only enrich the `Report`; `main.rs` decides the final exit code based on `Report.ok()` and its own `Result<…, ExitCode>` returns. | `fn load() -> … ExitCode` and `fn cmd_claim(...) -> ExitCode`; audit functions never return `ExitCode`. |

**Conclusion:** There are **no mismatches** between the two files concerning error types, envelope assumptions, or public‑function contracts. The audit module is deliberately designed to be fallible‑by‑accumulation (via `Report`), and `main.rs` correctly treats it as a consumer‑side helper, handling its own I/O and CLI errors with `ExitCode`. The evidence above shows the contracts line up precisely.
