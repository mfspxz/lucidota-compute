# Burn execution exec-1ca24d096083

- ts: 2026-10-08T20:31:50Z
- lane: nvidia
- task_id: task-1bb95e0b9c38
- kind: audit_rs (round 3)
- objective: audit indy-reads lib.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d0cd72358db2a60f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 32609
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1ca24d096083"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1ca24d096083.txt

## Output excerpt

**PUBLIC API TABLE**

| Item | Signature | Contract (inputs → outputs, invariants) |
|------|-----------|------------------------------------------|
| `provenance::report` | `pub fn report() -> serde_json::Value` | Takes no input; returns a JSON object containing static build‑time fields (`service`, `version`, `commit`, `branch`, `dirty_worktree`, `rustc`, `built_at`). Invariant: all fields are present as strings (except `dirty_worktree` which is a bool). |
| `provenance::vcs_clean` | `pub fn vcs_clean() -> bool` | Takes no input; returns `true` iff the binary was built from a real VCS commit (`INDY_BUILD_COMMIT` ≠ `"no-vcs"`) and the worktree is clean (`INDY_BUILD_DIRTY` ≠ `"true"`). Invariant: result reflects the values injected by `build.rs`. |

**EVIDENCE VIOLATIONS**

- Lines 25‑30 (inside `provenance::report`): The function records build‑time provenance using `env!` macros, but there is no visible evidence path showing that `build.rs` actually populates `INDY_BUILD_*` variables. A claim of “verified provenance” lacks an explicit link to the build script.  
- Line 36 (`provenance::vcs_clean`): The function asserts a clean VCS state based solely on `env!("INDY_BUILD_COMMIT")` and `env!("INDY_BUILD_DIRTY")`. No evidence is shown that these variables are set correctly by the build process, so the claim of a verified clean tree is unsubstantiated.

**PANIC SURFACES**

- None. The file contains no `unwrap`, `expect`, `panic!`, or `unreachable!` outside `#[cfg(test)]`.

**TOP 3 RISKS**

1. **Risk:** Provenance data may be inaccurate or missing if `build.rs` fails to set the expected environment variables.  
   **Remediation:** Add a runtime sanity check (e.g., in `report`) that verifies each env var is non‑empty and logs an error or returns an error value if not; ensure CI builds the crate with a verified `build.rs` that sets these variables.

2. **Risk:** `vcs_clean` uses a weak heuristic (only checks for `"no-vcs"` and `"true"`), allowing false positives (e.g., a dirty tree reported as clean if the variable is misset).  
   **Remediation:** Strengthen the check: validate that `INDY_BUILD_COMMIT` matches a Git hash regex (`[0-9a-f]{40}`) and that `INDY_BUILD_DIRTY` is exactly `"true"` or `"false"`; treat any mismatch as unclean.

3. **Risk:** Empty or malformed env vars produce misleading JSON (e.g., empty strings) that could be mistaken for valid provenance.  
   **Remediation:** Provide default `"unknown"` values for missing vars and treat empty strings as invalid, or return an `Result<serde_json::Value, ProvenanceError>` to force callers to handle missing data.
