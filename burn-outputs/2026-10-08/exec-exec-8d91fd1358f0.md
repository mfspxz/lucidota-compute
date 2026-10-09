# Burn execution exec-8d91fd1358f0

- ts: 2026-10-08T20:41:09Z
- lane: nvidia
- task_id: task-a1203ad8b344
- kind: audit_rs (round 6)
- objective: audit indy-reads lib.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d012f5647b18f882
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 9801
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8d91fd1358f0"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8d91fd1358f0.txt

## Output excerpt

**PUBLIC API TABLE**
- `pub fn report() -> serde_json::Value`  
  *Inputs:* none. *Outputs:* JSON object with fields `service`, `version`, `commit`, `branch`, `dirty_worktree`, `rustc`, `built_at`. *Invariant:* each field reflects the value of the corresponding compile‑time `env!` variable injected by `build.rs`; assumes those vars are present and correctly set.
- `pub fn vcs_clean() -> bool`  
  *Inputs:* none. *Outputs:* `true` if the binary was built from a real VCS commit with a clean working tree, otherwise `false`. *Invariant:* returns `true` only when `INDY_BUILD_COMMIT` ≠ `"no-vcs"` **and** `INDY_BUILD_DIRTY` ≠ `"true"`; otherwise `false`.

**EVIDENCE VIOLATIONS**
- Lines 13‑22 (`report()`): The function claims to return verified build‑time provenance, but there is no runtime evidence that the `env!` values actually correspond to the source from which the binary was built; the claim relies solely on compile‑time constants without an external proof path.  
- Lines 25‑27 (`vcs_clean()`): The function asserts a “clean VCS” status based only on `env!` strings; no evidence links those strings to the actual repository state at build time.

**PANIC SURFACES**  
*None* – the file contains no `unwrap`, `expect`, `panic!`, or `unreachable!` outside `#[cfg(test)]`.

**TOP 3 RISKS**
1. **Missing or incorrect build‑time env vars** – If `build.rs` fails to set the `INDY_BUILD_*` variables, the provenance JSON will contain empty or placeholder values, misleading auditors. *Remediation:* Make `build.rs` emit a compile‑time error if any required variable is absent, and provide default values that are clearly marked as unknown (e.g., `"unknown"`).
2. **Stale provenance after rebuild** – Developers may rebuild without updating `build.rs` (e.g., after a git commit), causing the binary to report outdated commit/branch/timestamp. *Remediation:* Have `build.rs` invoke `git` (or the VCS) directly at compile time to capture the current state, ensuring the env vars always reflect the actual source.
3. **No validation of env‑var content** – The functions assume the strings are well‑formed (e.g., version follows semver). Malformed values could break downstream consumers expecting specific formats. *Remediation:* Add lightweight validation (e.g., `assert!(!version.is_empty())`) in `report()` and return an `Err` or a sentinel value if validation fails, or document the contract clearly for consumers.
