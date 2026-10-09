# Burn execution exec-8ee46750315f

- ts: 2026-10-08T20:21:59Z
- lane: nvidia
- task_id: task-e6165e61d8f4
- kind: audit_rs (round 0)
- objective: audit indy-reads lib.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2675551f6de4f681
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22161
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8ee46750315f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8ee46750315f.txt

## Output excerpt

**PUBLIC API TABLE**

| Item | Contract (one‑line) |
|------|---------------------|
| `pub fn report() -> serde_json::Value` | **Inputs:** none. **Outputs:** JSON object containing `service`, `version`, `commit`, `branch`, `dirty_worktree`, `rustc`, `built_at`. **Invariant:** All fields are present and equal the values injected by `build.rs` at compile time. |
| `pub fn vcs_clean() -> bool` | **Inputs:** none. **Outputs:** `true` iff `INDY_BUILD_COMMIT != "no-vcs"` **and** `INDY_BUILD_DIRTY != "true"`. **Invariant:** Reflects whether the binary was built from a real VCS commit with a clean working tree. |

**EVIDENCE VIOLATIONS** (claims of PROVEN/verified without an evidence path)

- Lines **26‑31**: each `env!` inside `report()` assumes `build.rs` correctly populated `INDY_BUILD_*` variables; no proof that `build.rs` actually does this is shown in the file.  
- Line **37**: `vcs_clean()` likewise relies on `env!("INDY_BUILD_COMMIT")` and `env!("INDY_BUILD_DIRTY")` being set by `build.rs` without any evidence of that setup.

**PANIC SURFACES**  
*None* – the file contains no `unwrap`, `expect`, `panic!`, or `unreachable!` outside `#[cfg(test)]`.

**TOP 3 RISKS**

| Risk | Why it matters | Concrete remediation |
|------|----------------|----------------------|
| **Unverified build‑time provenance** – If `build.rs` fails to set the env vars, the functions return stale or placeholder data, giving a false sense of verified provenance. | Make `build.rs` assert that all required vars are present (e.g., `assert_eq!(option_env!("INDY_BUILD_COMMIT"), Some(_), "missing commit")`) or provide safe defaults and log a warning. Add a unit test that compiles a dummy crate with a mock `build.rs` to verify the vars are non‑empty. |
| **Incorrect dirty‑tree detection** – `vcs_clean()` treats any value other than the literal string `"true"` as clean; a typo like `"False"` or empty string would incorrectly report a clean tree. | Parse the flag robustly
