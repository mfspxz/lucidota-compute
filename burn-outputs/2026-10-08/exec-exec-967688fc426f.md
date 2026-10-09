# Burn execution exec-967688fc426f

- ts: 2026-10-08T21:00:57Z
- lane: nvidia
- task_id: task-ce66dd4ac1ae
- kind: audit_rs (round 12)
- objective: audit indy-reads lib.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e890622479fe4a41
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 26258
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-967688fc426f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-967688fc426f.txt

## Output excerpt

**PUBLIC API TABLE**

| Item | Contract (inputs → outputs, invariants) |
|------|------------------------------------------|
| `provenance::report()` | `() → serde_json::Value`; returns a JSON object with fields `service`, `version`, `commit`, `branch`, `dirty_worktree`, `rustc`, `built_at`. Invariants: each field reflects the value of the corresponding compile‑time env var set by `build.rs`. |
| `provenance::vcs_clean()` | `() → bool`; returns `true` iff `INDY_BUILD_COMMIT` ≠ `"no-vcs"` **and** `INDY_BUILD_DIRTY` ≠ `"true"`. Invariants: assumes the env vars contain literal strings as injected by the build script. |

**EVIDENCE VIOLATIONS**  
- Lines 26‑31: `report()` records version, commit, branch, dirty_worktree, rustc, built_at using `env!` macros. The claim that these values represent the binary’s source identity lacks a runtime evidence path (no hash/signature verification).  
- Line 37: `vcs_clean()` similarly relies on raw `env!` values without attestation that the build environment was trustworthy or that the binary hasn’t been tampered after compilation.

**PANIC SURFACES**  
*None* – the file contains no `unwrap`, `expect`, `panic!`, or `unreachable!` outside test configurations.

**TOP 3 RISKS**

| Risk | Why it’s consequential | Remediation |
|------|------------------------|-------------|
| **Unverified provenance claim** – The API asserts build‑time provenance but provides no cryptographic evidence, allowing a malicious actor to substitute a binary while still reporting fabricated env values. | Embed a signed artifact (e.g., a SHA‑256 hash of the source tree or a Sigstore signature) into the binary at build time and verify it at runtime before accepting the provenance data as trusted. |
| **Potential misreporting due to malformed env vars** – If `build.rs` incorrectly populates `INDY_BUILD_DIRTY` (e.g., `"yes"`), `vcs_clean()` will return a misleading boolean, breaking any logic that depends on a clean tree check. | Parse the env vars with strict validation (e.g., `match env!("INDY_BUILD_DIRTY") { "true" => true, "false" => false, _ => panic!("invalid dirty flag") }`) and fail the build if values are unexpected. |
| **No protection against post‑build tampering** – The provenance reflects only the state at compile time; an attacker could replace the binary after deployment and the service would still report the original (now false) provenance. | Integrate runtime integrity checks (e.g., verify a checksum or signature of the binary itself against a known good value stored in a secure location or delivered via a secure channel) before exposing provenance via `/health`. |
