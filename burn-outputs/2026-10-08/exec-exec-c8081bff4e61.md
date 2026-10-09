# Burn execution exec-c8081bff4e61

- ts: 2026-10-08T20:34:53Z
- lane: nvidia
- task_id: task-ee2ca62117dd
- kind: audit_rs (round 4)
- objective: audit indy-reads lib.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 989ab2d81c099679
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22070
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c8081bff4e61"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c8081bff4e61.txt

## Output excerpt

**PUBLIC API TABLE**

| Item | Signature | Contract (inputs → outputs, invariants) |
|------|-----------|------------------------------------------|
| `provenance::report` | `pub fn report() -> serde_json::Value` | Input: none. Output: JSON object with fields `service` (static `"indy-reads"`), `version` (value of `CARGO_PKG_VERSION`), `commit` (value of `INDY_BUILD_COMMIT`), `branch` (value of `INDY_BUILD_BRANCH`), `dirty_worktree` (boolean comparing `INDY_BUILD_DIRTY` to `"true"`), `rustc` (value of `INDY_BUILD_RUSTC`), `built_at` (value of `INDY_BUILD_TS`). Invariant: assumes the six `env!` macros expand to strings set by `build.rs`; no runtime validation. |
| `provenance::vcs_clean` | `pub fn vcs_clean() -> bool` | Input: none. Output: `true` iff `INDY_BUILD_COMMIT` ≠ `"no-vcs"` **and** `INDY_BUILD_DIRTY` ≠ `"true"`. Invariant: trusts that the two environment variables are correctly populated by `build.rs`; does not verify their format or authenticity. |

---

**EVIDENCE VIOLATIONS** (places where a claim could be recorded as PROVEN/verified without an evidence path)

- **Lines 24‑34** (`provenance::report`): The function claims to provide build‑time provenance, yet the returned JSON is assembled solely from compile‑time `env!` macros. There is no runtime evidence (e.g., hash, signature) linking these values to the actual source tree or build process.  
- **Lines 36‑39** (`provenance::vcs_clean`): The comment states the function returns true when the binary was built from a real VCS commit with a clean tree, but the implementation merely compares two environment‑variable strings to literals. No evidence that those variables reflect genuine VCS state is provided.  

---

**PANIC SURFACES**  
*No `unwrap`, `expect`, `panic!`, or `unreachable!` appear outside `#[cfg(test)]`. Hence, no panic surfaces to report.*

---

**TOP 3 RISKS**

| Rank | Finding | Why it’s consequential | Concrete remediation |
|------|---------|------------------------|----------------------|
| 1 | **Unverified provenance data** – `report()` can be spoofed by tampering with the build environment; consumers may falsely trust the binary’s origin. | Undermines the core guarantee that the governor (and any transport) can compare runtime truth against source truth. | Replace the plain `env!` collection with a cryptographically signed attestation: at build time, compute a hash (e.g., SHA‑256) of the source tree, sign it with a project key, embed the signature and hash as static constants, and at runtime verify the signature before returning the JSON. |
| 2 | **Weak `vcs_clean()` validation** – Only string inequality checks; an attacker can set `INDY_BUILD_COMMIT` to any non‑`"no-vcs"` value (e.g., `"attacker"` ) and obtain `true`. | False claim of a clean VCS state could be used to bypass integrity checks elsewhere in the system. | Validate the format of `INDY_BUILD_COMMIT` (e.g., 40‑hex‑char git SHA) and ensure `INDY_BUILD_DIRTY` is exactly `"true"` or `"false"`; return `Result<
