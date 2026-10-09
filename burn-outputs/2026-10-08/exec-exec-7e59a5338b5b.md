# Burn execution exec-7e59a5338b5b

- ts: 2026-10-08T20:54:32Z
- lane: nvidia
- task_id: task-da38ac4efa53
- kind: cross_review (round 11)
- objective: cross-file contract agreement: audit.rs vs main.rs
- task_class: reasoning value: 0.7
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 940ca5f53e16d899
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25206
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-7e59a5338b5b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7e59a5338b5b.txt

## Output excerpt

**Mismatches found**

| # | File (line) | Description | Severity | Which side should change | Why |
|---|-------------|-------------|----------|--------------------------|-----|
| 1 | `audit.rs` ≈ line 28 (the call to `ledger::verify_chain(entries)`) | `integrity` assumes `ledger::verify_chain` returns a `Result` whose error type implements `std::fmt::Display` (it is used directly in `format!("integrity: {}", e)`). | Medium | **audit.rs** (or the `ledger` crate) | If `ledger::verify_chain` ever returns an error type that does **not** implement `Display`, the line will fail to compile. The call site should either constrain the error type (`where E: std::fmt::Display`) or convert the error to a `String` via `e.to_string()` (which works for any `Error: std::error::Error`). |
| 2 | `audit.rs` ≈ line 55‑57 (the `match model::fold(entries) { … }` block) | `semantics` only handles the `Ok` branch of `model::fold`. The `Err` case is ignored, so a folding error would be silently dropped and the audit would report success even though the ledger is malformed. | High | **audit.rs** | Add an `Err(e) => rep.fail(format!("semantics: model fold failed: {}", e))` branch (or similar) so that any model‑level error is recorded in the `Report`. |
| 3 | `main.rs` ≈ line 16 (`fn load() -> Result<Vec<Map<String, Value>>, ExitCode>`) | `load` maps any error from `ledger::read_strict` straight to `ExitCode::3`. It does **not** propagate the underlying ledger error details to the caller (unlike `audit::integrity`, which turns the error into a human‑readable string). | Low | **main.rs** (optional) | If richer diagnostics are desired, `load` could return the original error (or at least print it) before converting to an `ExitCode`. Not a functional mismatch, but a divergence in error‑reporting style. |
| 4 | `main.rs` ≈ line 78 (`fn cmd_assert(kv: &BTreeMap<String, String>) -> ExitCode`) – truncated snippet | The function begins to read `evidence` but the snippet ends before showing error handling. Assuming the real code mirrors `cmd_claim`, it likely calls `ledger::append` and maps `Err` to `ExitCode::3`. This matches the pattern used elsewhere, so no mismatch is evident from the visible part. | – | – | – |

**Where the two files *agree***  

* **Public‑function contract** – Both `audit::integrity`, `audit::semantics`, and `audit::freshness` (as used in `main::read_gates`) take the same parameters: `&[Map<String, Value>]` (the ledger entries) and `&mut audit::Report`, and they return `()` while mutating the `Report`. `main::read_gates` respects this contract exactly.  
* **Envelope assumption** – Both files treat each ledger entry as a `serde_json::Map<String, Value>` and check for the presence of the same kinds of required fields (`kind`, `schema`, `prev_hash`, `hash`, `recorded_at`, `actor`, `state`, etc.). No contradictory assumptions about the shape of the JSON objects are visible.  
* **Error‑propagation style** – Both modules convert lower‑level `Result` errors into au
