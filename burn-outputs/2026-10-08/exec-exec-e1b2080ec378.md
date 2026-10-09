# Burn execution exec-e1b2080ec378

- ts: 2026-10-08T21:04:10Z
- lane: nvidia
- task_id: task-28ed75008d61
- kind: audit_rs (round 13)
- objective: audit indy-reads lib.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2b50a135dbc1b384
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23612
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e1b2080ec378"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e1b2080ec378.txt

## Output excerpt

**PUBLIC API TABLE**  
- `pub fn report() -> serde_json::Value` (ln 23‑33) – inputs: none; output: JSON object containing service name, version, VCS commit, branch, dirty flag, rustc version, build timestamp; invariant: fields reflect the values injected by `build.rs` at compile time.  
- `pub fn vcs_clean() -> bool` (ln 36‑38) – inputs: none; output: `true` iff the binary was built from a real VCS commit with a clean working tree; invariant: relies solely on the two environment variables `INDY_BUILD_COMMIT` and `INDY_BUILD_DIRTY`.

**EVIDENCE VIOLATIONS**  
- Claim that the binary “carries its own source identity” (ln 19‑21) – no evidence path; the function merely returns whatever strings were baked in by `build.rs`.  
- Claim that `vcs_clean()` tells whether the tree is clean (ln 35) – no evidence path; the result is derived from untrusted environment variables without any verification that they originate from a genuine VCS state.

**PANIC SURFACES**  
- None. No `unwrap`, `expect`, `panic!`, or `unreachable!` appear outside `#[cfg(test)]`.

**TOP 3 RISKS**  
1. **Spoofable provenance** – An attacker can supply arbitrary values for the `INDY_BUILD_*` vars (or compromise `build.rs`) and cause `report()` to emit false metadata, breaking the audit trail. *Remediation*: embed a signed digest of the source tree (e.g., a minisign or PGP signature) generated at build time and verify it at runtime before accepting the provenance.  
2. **Invalid VCS‑state detection** – `vcs_clean()` accepts any non‑`"no-vcs"` commit string and any value not equal to `"true"` for the dirty flag, allowing a dirty or non‑VCS build to be reported as clean. *Remediation*: validate that `INDY_BUILD_COMMIT` matches a regex for a hex commit hash (e.g., `^[0-9a-f]{40}$`) and parse `INDY_BUILD_DIRTY` with `str::parse::<bool>()`, returning `false` on failure.  
3. **Missing error handling for malformed env! values** – If a variable is set but contains unexpected content (e.g., empty string), the JSON may still be produced but fields will be meaningless, leading to misleading health‑check outputs. *Remediation*: add a compile‑time `const fn` that checks each `env!` against allowed patterns and emits a `compile_error!` on mismatch, or return a `Result` from `report()`/`vcs_clean()` that propagates validation errors.

---

### ROUND 2 – Adversarial Re‑Pass  
**Weakest claim:** the statement in ln 35 (“True when the binary was built from a real VCS commit with a clean tree.”) is backed only by `vcs_clean()`’s Boolean expression.  

**Break‑in scenario:**  
- Set `INDY_BUILD_COMMIT="not-a-real-hash"` (any string ≠ `"no-vcs"`).  
- Set `INDY_BUILD_DIRTY="false"` (or any value other than the literal `"true"`).  
Under these conditions `vcs_clean()` returns `true` despite the source tree being dirty or the commit being fabricated.  

**Exploit:** An attacker who controls the build environment (e.g., a compromised CI runner) can inject these values, causing the runtime health endpoint to f
