# Burn execution exec-9a86772d5eea

- ts: 2026-10-08T21:20:31Z
- lane: nvidia
- task_id: task-9f4430700d75
- kind: cross_review (round 18)
- objective: cross-file contract agreement: audit.rs vs lib.rs
- task_class: reasoning value: 0.7
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f95e8a563dbd7566
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11134
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9a86772d5eea"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9a86772d5eea.txt

## Output excerpt

**Agreement:** The two files are compatible; there are **no mismatches** in error types, envelope assumptions, or public‑function contracts.

**Evidence of agreement**

| File | What it contains | Why it shows agreement |
|------|------------------|------------------------|
| `audit.rs` | Defines the `Report` type, the `integrity`, `semantics`, `evidence`, `freshness`, `reprobe`, `full` functions (only the first two are shown in the excerpt), and related constants. All functions take `&[Map<String, Value>]` and `&mut Report` and return `()` (errors are accumulated in `Report`). | These constitute the public API of the `audit` module. |
| `lib.rs` | Re‑exports the modules `audit`, `bundle`, `canon`, `envelope`, `ledger`, `model`, `probe`, `time` with `pub mod …;`. No types, functions, or error definitions are declared here. | By re‑exporting `audit`, `lib.rs` makes exactly the same public items that `audit.rs` defines available to crate users. No new or conflicting signatures are introduced. |

Since `lib.rs` does not introduce any own error types, envelope assumptions, or function signatures, there is nothing for it to disagree with. The public contract exposed by the crate is solely the one defined in `audit.rs`, and `lib.rs` merely forwards it unchanged. Therefore, the two files are in full agreement.
