# Burn execution exec-10d98bbb785d

- ts: 2026-10-08T20:51:17Z
- lane: nvidia
- task_id: task-9d9b9be117a6
- kind: cross_review (round 10)
- objective: cross-file contract agreement: audit.rs vs main.rs
- task_class: reasoning value: 0.7
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8a3a9d7352f058b2
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24028
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-10d98bbb785d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-10d98bbb785d.txt

## Output excerpt

**Audit.rs ↔ Main.rs – Error types, envelope assumptions, public‑function contracts**

| # | Location (file : line) | What is checked | Mismatch description | Severity | Who should change & why |
|---|------------------------|----------------|----------------------|----------|--------------------------|
| 1 | `audit.rs:38‑45` (integrity loop) vs `main.rs:23‑30` (`load`) | **Envelope assumption – required top‑level keys** | `audit::integrity` insists every entry contain the keys `["kind","schema","prev_hash","hash","recorded_at"]`. `main::load` only calls `ledger::read_strict()` which guarantees *valid JSON* and *schema‑level parsing* but does **not** verify that each map actually possesses those fields. If the ledger returns an entry missing, e.g., `"schema"`, `audit::integrity` will push a failure, while `main` will have already succeeded in loading the entry and will continue to call the audit functions. | Medium | **Main.rs** – either make `load()` validate the presence of those keys (returning an `ExitCode::3` on mismatch) **or** relax `audit::integrity` to treat missing keys as non‑fatal warnings. The former keeps the audit’s contract strict and pushes validation to the ingestion layer, which is the usual place for envelope checks. |
| 2 | `audit.rs:71‑73` (`semantics` → `model::fold`) vs `main.rs:55‑66` (`cmd_claim`) | **Error‑type propagation** | `audit::semantics` (and `integrity`, `freshness`) report problems **only** by mutating the passed `Report` (`rep.fail/warn`). They never return a `Result`. `main::cmd_claim` (and `cmd_assert`) return an `ExitCode` to the CLI caller. The two layers therefore use *different* error‑propagation mechanisms: internal audit uses an accumulator (`Report`); the CLI layer uses immediate `ExitCode`. This is not a functional mismatch as long as the caller (`read_gates`) checks `rep.ok()` after each audit step – which it does. However, the contract is *implicit*: if a future caller forgets to check `rep.ok()`, errors will be silently ignored. | Low | **Audit.rs** – add a helper `pub fn into_result(self) -> Result<(), Vec<String>>` that converts a `Report` into a `Result` (err on any failure). This gives callers an explicit way to propagate audit failures without relying on a manual `ok()` check, making the contract clearer and reducing the chance of misuse. |
| 3 | `audit.rs:9‑12` (constants `FRESHNESS_WINDOW_SECS`, `CLOCK_SKEW_SECS`) vs `main.rs:38‑55` (`read_gates`) | **Usage of freshness constants** | The constants are defined in `audit.rs` and are used **only** by `audit::freshness` (not shown in the snippet but implied). `main::read_gates` calls `audit::freshness` directly, so the constants are correctly consumed. No mismatch. | – | – |
| 4 | `audit.rs:15‑27` (`Report` struct & methods) vs `main.rs:23‑30` (`load`) & `main.rs:55‑66` (`cmd_claim`) | **Public‑function contract – Report handling** | `audit::Report` is a plain data struct with `fail`, `warn`, `ok`. All callers in `main.rs` (`read_gates`, indir
