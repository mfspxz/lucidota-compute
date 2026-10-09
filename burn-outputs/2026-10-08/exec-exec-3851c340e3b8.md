# Burn execution exec-3851c340e3b8

- ts: 2026-10-08T20:14:20Z
- lane: nvidia
- task_id: task-a4b45da3457e
- kind: audit_rs (round 0)
- objective: audit indy-reads lib.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ac075d35ba3d21ea
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22346
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3851c340e3b8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3851c340e3b8.txt

## Output excerpt

**PUBLIC API TABLE**  
| Item | Signature | Contract (inputs → outputs, invariants) |
|------|-----------|------------------------------------------|
| `provenance::report` | `pub fn report() -> serde_json::Value` | **Input:** none. **Output:** a JSON object containing the fields `service`, `version`, `commit`, `branch`, `dirty_worktree`, `rustc`, `built_at`. **Invariant:** each field is a non‑empty string (except `dirty_worktree` which is a boolean) provided the build script set the corresponding env vars. |
| `provenance::vcs_clean` | `pub fn vcs_clean() -> bool` | **Input:** none. **Output:** `true` iff the binary was built from a real VCS commit (`INDY_BUILD_COMMIT` ≠ `"no-vcs"`) and the worktree was clean (`INDY_BUILD_DIRTY` ≠ `"true"`). **Invariant:** relies on the build script to populate `INDY_BUILD_COMMIT` and `INDY_BUILD_DIRTY`; if they are missing the code will not compile. |

---

**EVIDENCE VIOLATIONS**  
*Any place where a claim of provability/veracity is made without an explicit evidence path in the code.*

| Location (line) | Claim / Comment | Missing evidence path |
|-----------------|-----------------|-----------------------|
| 18‑20 (comment block) | “Build‑time provenance (C1). Baked in by **build.rs**: the binary carries its own source identity …” | No call to or reference to `build.rs`; the provenance is assumed to be supplied by an external script that is not invoked or verified here. |
| 22‑32 (function `report`) | Returns JSON with values taken from `env!` macros. | The correctness of the values depends entirely on `build.rs` setting the env vars; if the script fails or is omitted, the function still compiles (using default empty strings) and returns potentially false provenance without any runtime check. |
| 34‑36 (function `vcs_clean`) | Returns a boolean claiming a clean VCS state. | Same dependency on `build.rs` for `INDY_BUILD_COMMIT` and `INDY_BUILD_DIRTY`; no validation that those vars are present or sane. |

---

**PANIC SURFACES**  
*No `unwrap`, `expect`, `panic!`, or `unreachable!` appear outside `#[cfg(test)]` in this file.*  
**Result:** **None**.

---

**TOP 3 RISKS**

| Rank | Risk | Why it’s consequential | Concrete remediation |
|------|------|------------------------|----------------------|
| 1 | **Unverified provenance data** – The functions trust env vars set by an external `build.rs`. If the build script is missing, mis‑configured, or supplies placeholder values, the service will emit false provenance, undermining the audit trail. | An attacker or accidental mis‑build could lead reviewers to believe the binary matches source when it does not, breaking the core trust model. | • Add a `build.rs` that **fails the build** if any of `INDY_BUILD_COMMIT`, `INDY_BUILD_BRANCH`, `INDY_BUILD_DIRTY`, `INDY_BUILD_RUSTC`, `INDY_BUILD_TS` are unset or empty.<br>• At runtime, expose a fallback that returns an `Option<serde_json::Value>`/`Option<bool>` and logs an error when data is missing, allowing the host to detec
