# Burn execution exec-f6f6f61f2008

- ts: 2026-10-08T20:28:25Z
- lane: nvidia
- task_id: task-5f8ffc5058f6
- kind: audit_rs (round 2)
- objective: audit indy-reads lib.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ca7ab3cf88a2a173
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21336
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f6f6f61f2008"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f6f6f61f2008.txt

## Output excerpt

**PUBLIC API TABLE**  
| Item | Signature | Contract (inputs → outputs, invariants) |
|------|-----------|------------------------------------------|
| `provenance::report` | `pub fn report() -> serde_json::Value` | *Input*: none. *Output*: a JSON object with fixed keys `service`, `version`, `commit`, `branch`, `dirty_worktree`, `rustc`, `built_at`. *Invariant*: each value comes from a compile‑time `env!` macro; the object is always valid JSON. |
| `provenance::vcs_clean` | `pub fn vcs_clean() -> bool` | *Input*: none. *Output*: `true` iff the build was from a real VCS commit (`INDY_BUILD_COMMIT ≠ "no-vcs"`) and the worktree is clean (`INDY_BUILD_DIRTY ≠ "true"`). *Invariant*: result reflects the two compile‑time flags only. |

---

**EVIDENCE VIOLATIONS**  
| Location (line) | Claim / Issue | Why it lacks an evidence path |
|-----------------|---------------|------------------------------|
| Lines 26‑31 (each `env!` inside `report`) | The JSON fields are presented as *provenance* of the binary. | The values depend on `build.rs` setting the environment variables; if `build.rs` is omitted, mis‑configured, or supplies wrong data, the claim cannot be verified at runtime. |
| Line 37 (`env!("INDY_BUILD_COMMIT")` and `env!("INDY_BUILD_DIRTY")` in `vcs_clean`) | The function asserts a “clean tree” status. | Same provenance dependency: the boolean is only as trustworthy as the build‑time flags; no runtime check against the actual source tree is performed. |

---

**PANIC SURFACES**  
*None* – the file contains no `unwrap`, `expect`, `panic!`, or `unreachable!` outside `#[cfg(test)]`.

---

**TOP 3 RISKS & REMEDIATIONS**

| # | Risk (consequence) | Concrete Remediation |
|---|--------------------|----------------------|
| 1 | **Misleading provenance** – `report()` may return fabricated or stale metadata, causing auditors to trust an incorrect binary. | Add a runtime sanity check in CI: after building, run the binary (or a test harness) and compare the `commit` field from `provenance::report()` with the output of `git rev-parse HEAD`; also verify `dirty_worktree` matches `git diff-index --quiet HEAD`. Fail CI if they differ. |
| 2 | **False clean‑tree signal** – `vcs_clean()` could return `true` when the source is actually dirty or lacks a VCS commit, hiding tampering. | Extend the CI check above to also evaluate the boolean: assert that `vcs_clean()` equals `(commit != "no-vcs" && dirty_flag == false)` derived from the same git commands. |
| 3 | **Missing test coverage** – regression in the provenance logic could go unnoticed. | Add a unit test module under `#[cfg(test)]` that temporarily sets the relevant environment variables via `std::env::set_var` (using `scopeguard` or `with_env` crate) and asserts the expected JSON structure and boolean outcomes. Ensure `cargo test
