# Burn execution exec-d466145e730c

- ts: 2026-10-08T20:38:07Z
- lane: nvidia
- task_id: task-2ada1dba1e78
- kind: audit_rs (round 5)
- objective: audit indy-reads lib.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3f2cfc85ade1c037
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21668
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d466145e730c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d466145e730c.txt

## Output excerpt

**PUBLIC API TABLE**  
| Item | Line | Contract (inputs → outputs, invariants) |
|------|------|------------------------------------------|
| `pub fn report() -> serde_json::Value` | 22‑32 | Takes no input; returns a JSON object containing static build‑time fields (`service`, `version`, `commit`, `branch`, `dirty_worktree`, `rustc`, `built_at`). Invariant: all fields are present and are strings except `dirty_worktree` (bool). |
| `pub fn vcs_clean() -> bool` | 35‑37 | Takes no input; returns `true` iff `INDY_BUILD_COMMIT` is not `"no-vcs"` **and** `INDY_BUILD_DIRTY` is not `"true"`. Invariant: result reflects the cleanliness of the source tree at build time. |

**EVIDENCE VIOLATIONS**  
- Lines 23‑30: `report()` records provenance using `env!` macros. The claim that the binary “carries its own source identity” is recorded without any runtime evidence that the environment variables were actually supplied by the build system.  
- Line 36: `vcs_clean()` similarly relies on `env!` without verifying that the variables exist; a missing or malformed variable would cause the function to return a value based on an empty string, which is not evidenced.  

**PANIC SURFACES**  
*None* – there are no `unwrap`, `expect`, `panic!`, or `unreachable!` outside `#[cfg(test)]`.

**TOP 3 RISKS & REMEDIATIONS**  

| # | Risk (with line refs) | Consequence | Deterministic CI check (non‑LLM) |
|---|-----------------------|-------------|---------------------------------|
| 1 | **Unchecked build‑time env vars** – `env!` calls in `report()` (23‑30) and `vcs_clean()` (36). If the build script fails to define them, the binary records bogus provenance, breaking the audit trail. | Misleading provenance; inability to detect tampered or incorrectly built binaries. | Add a compile‑time guard: `const _: () = { let _ = option_env!("INDY_BUILD_COMMIT").expect("INDY_BUILD_COMMIT must be set"); let _ = option_env!("INDY_BUILD_DIRTY").expect("INDY_BUILD_DIRTY must be set"); };`. CI will fail to build if any required var is missing. |
| 2 | **No unit tests for provenance functions** – absence of tests means regressions in logic (e.g., typo in env var name) are not caught. | Silent corruption of provenance data; audit failures only discovered post‑release. | Add a test module under `#[cfg(test)]` that uses `std::env::set_var` to define the vars, calls `report()` and `vcs_clean()`, and asserts expected JSON/bool. CI runs `cargo test`; missing test causes build‑time failure to satisfy coverage gate (e.g., `cargo tarpaulin --fail-under 80`). |
| 3 | **Stale timestamps if build.rs does not rerun on source changes** – not visible in this file but implied by the provenance claim. If `INDY_BUILD_TS` is not updated, `/health` reports an outdated build time, misleading reviewers. | False sense of freshness; inability to detect that a binary was rebuilt from unchanged source. | In CI, after a clean build, touch a source file, rebuild, and verify that the `built_at` field in the binary’s JSON outpu
