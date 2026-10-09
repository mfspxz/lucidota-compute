# Burn execution exec-e96e2170eec5

- ts: 2026-10-08T20:44:29Z
- lane: nvidia
- task_id: task-fa58deac05b0
- kind: audit_rs (round 7)
- objective: audit indy-reads lib.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 60fd3466a41437b7
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16141
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e96e2170eec5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e96e2170eec5.txt

## Output excerpt

**PUBLIC API TABLE**  
| Item | Line | Contract (inputs → outputs, invariants) |
|------|------|------------------------------------------|
| `pub fn report() -> serde_json::Value` | 23‑33 | `() → serde_json::Value`; returns a JSON object with fixed keys (`service`, `version`, `commit`, `branch`, `dirty_worktree`, `rustc`, `built_at`). No input; invariant: each field corresponds to the compile‑time env! variable injected by `build.rs`. |
| `pub fn vcs_clean() -> bool` | 36‑38 | `() → bool`; returns `true` iff the binary was built from a real VCS commit (`INDY_BUILD_COMMIT` ≠ `"no-vcs"`) and the worktree is clean (`INDY_BUILD_DIRTY` ≠ `"true"`). No input; invariant: result reflects the two env! checks only. |

**EVIDENCE VIOLATIONS**  
- Lines 23‑33: `report()` claims to provide verifiable build‑time provenance, but the value is derived solely from untrusted compile‑time env! variables with no cryptographic signature or tamper‑evident proof linking the output to the actual source revision.  
- Lines 36‑38: `vcs_clean()` asserts a clean‑tree status based solely on env! strings; there is no evidence path (e.g., signed commit hash) to confirm that the env! values truly reflect the VCS state.

**PANIC SURFACES**  
- None. The file contains no `unwrap`, `expect`, `panic!`, or `unreachable!` outside `#[cfg(test)]`.

**TOP 3 RISKS**  

1. **Risk:** Spoofed provenance – an attacker could modify `build.rs` to inject false `INDY_BUILD_*` env! values, making `report()` and `vcs_clean()` emit misleading claims without detection.  
   **Remediation:** Replace raw env! injection with a signed provenance artifact (e.g., embed a SHA‑256 of the source tree signed by a private key; verify the signature at runtime using a bundled public key).  

2. **Risk:** Missing or malformed env! variables – if `build.rs` fails to set any of the expected variables, compilation will break, but subtle mismatches (e.g., extra whitespace) could cause runtime logic errors (e.g., `vcs_clean()` mis‑evaluates).  
   **Remediation:** Add a `const fn` that validates each env! at compile time (e.g., `assert!(env!("INDY_BUILD_COMMIT").len() == 40);` for a Git SHA) and provide a fallback `#[cfg(not(...))]` that yields a deterministic error value rather than panic‑like behavior.  

3. **Risk:** No integrity check on the JSON output – downstream consumers trust the structure; a malformed string (e.g., containing newlines) could break parsers or enable injection attacks if the JSON is concatenated unsafely.  
   **Remediation:** Serialize via `serde_json::to_string` and validate UTF‑8; alternatively, return a strongly‑typed struct instead of raw `serde_json::Value` to guarantee shape safety.
