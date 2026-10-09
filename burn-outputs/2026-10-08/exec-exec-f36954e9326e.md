# Burn execution exec-f36954e9326e

- ts: 2026-10-08T20:25:15Z
- lane: nvidia
- task_id: task-0bd487940a2b
- kind: audit_rs (round 1)
- objective: audit indy-reads lib.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a7399d9db64b0e0b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24431
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f36954e9326e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f36954e9326e.txt

## Output excerpt

**Internal reasoning (≈150 tokens)**  
The file only exposes two pub functions in `mod provenance`. Both rely on `env!` macros injected by `build.rs`. No panics or unsafe code appear. The main trust claim is that the binaries carry verifiable source identity; this hinges on the correctness and integrity of the injected env vars. If those vars can be spoofed, the provenance functions can return misleading values without any evidence path. We therefore flag evidence‑validation gaps, note the absence of panic surfaces, and prioritize risks around unverified build‑time data. The adversarial pass shows that `vcs_clean()` can be forced true by setting arbitrary env vars, breaking its claim.

---

### 1. PUBLIC API TABLE
| Item | Signature | One‑line contract |
|------|-----------|-------------------|
| `provenance::report` | `pub fn report() -> serde_json::Value` | Returns a JSON object containing service name, version, VCS commit, branch, dirty flag, rustc version, and build timestamp; assumes these fields are correctly injected at build time. |
| `provenance::vcs_clean` | `pub fn vcs_clean() -> bool` | Returns `true` iff `INDY_BUILD_COMMIT` is not `"no-vcs"` **and** `INDY_BUILD_DIRTY` is not `"true"`; intended to indicate a clean, real‑VCS build. |

### 2. EVIDENCE VIOLATIONS
| Location (line) | Claim | Missing evidence path |
|-----------------|-------|-----------------------|
| 26‑31 (`report`) | The JSON fields reflect the actual source used to build the binary. | No runtime check that the `env!` values correspond to the true VCS state; they could be incorrectly supplied by a malicious or faulty `build.rs`. |
| 35‑38 (`vcs_clean`) | The function reports whether the binary was built from a real VCS commit with a clean tree. | Relies solely on string comparison of `env!` values; an attacker can set `INDY_BUILD_COMMIT` to any non‑`"no-vcs"` string and `INDY_BUILD_DIRTY` to anything other than `"true"` to obtain `true` without any VCS verification. |

### 3. PANIC SURFACES
*None* – the file contains no `unwrap`, `expect`, `panic!`, or `unreachable!` outside `#[cfg(test)]`.

### 4. TOP 3 RISKS
| Rank | Risk | Concrete remediation |
|------|------|----------------------|
| 1 | **Unverified build‑time provenance** – `env!` values may be incorrect or spoofed, leading to false claims in `report` and `vcs_clean`. | Have `build.rs` generate a cryptographic hash (e.g., SHA‑256) of the source tree and embed it; at runtime, compute the hash of the bundled source (or a verified artifact) and compare, returning an error if they differ. |
| 2 | **Dirty‑worktree heuristic is fragile** – `env!("INDY_BUILD_DIRTY") == "true"` assumes a exact string match; typos or different casing cause false negatives. | Normalize the value (e.g., `.to_lowercase() == "true"`) or define a strict enum via `build.rs` that can only be `"true"` or `"false"`. |
| 3 | **No fallback for missing env vars** – If `build.rs` fails to set a variable, compilation fails, but the failure mode is not
