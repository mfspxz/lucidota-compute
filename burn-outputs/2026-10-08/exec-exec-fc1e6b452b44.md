# Burn execution exec-fc1e6b452b44

- ts: 2026-10-08T20:47:44Z
- lane: nvidia
- task_id: task-36cba9c5b2e4
- kind: audit_rs (round 8)
- objective: audit indy-reads lib.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: cc9d10a8286be490
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16621
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fc1e6b452b44"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fc1e6b452b44.txt

## Output excerpt

**PUBLIC API TABLE**  
| Item | Contract (inputs → outputs, invariants) |
|------|------------------------------------------|
| `pub fn provenance::report() -> serde_json::Value` | → JSON object containing service name, version, commit, branch, dirty flag, rustc version, timestamp. No inputs; assumes build.rs injected the env vars. |
| `pub fn provenance::vcs_clean() -> bool` | → `true` iff `INDY_BUILD_COMMIT` ≠ `"no-vcs"` **and** `INDY_BUILD_DIRTY` ≠ `"true"`; otherwise `false`. No inputs; assumes env vars are present. |

**EVIDENCE VIOLATIONS**  
- Lines 13‑22 (`provenance::report`): Claims the binary carries its own source identity, but the truth of that claim depends on `build.rs` setting the six `INDY_BUILD_*` env vars. No runtime evidence that those vars were actually supplied by the build script.  
- Line 26 (`provenance::vcs_clean`): Claims a clean VCS state based solely on `env!("INDY_BUILD_DIRTY")`. If `build.rs` fails to set this var, the claim is unverified.

**PANIC SURFACES**  
- None. No `unwrap`, `expect`, `panic!`, or `unreachable!` appear outside `#[cfg(test)]`.

**TOP 3 RISKS**  
1. **Unverified provenance data** – If `build.rs` is skipped or misconfigured, the service may report false or empty provenance, breaking auditability.  
   *Remediation:* Make `build.rs` generate a fallback `provenance.rs` with deterministic default values (e.g., `"unknown"` for commit) and add a unit test that asserts all fields are non‑empty after a normal build.  
2. **Stale provenance** – Incremental builds may not re‑run `build.rs`, leaving outdated env vars (e.g., old commit hash).  
   *Remediation:* Touch a dummy file in `build.rs` that forces Cargo to re‑run the script on any source change, or store the provenance constants in a separate file that is always recompiled.  
3. **No format validation** – The commit/hash, branch, timestamp, etc., are assumed to be well‑formed; malformed values could break downstream consumers expecting specific patterns.  
   *Remediation:* Add a `#[cfg(test)]` test that parses the output of `provenance::report()` and validates each field against known regexes (commit: `[0-9a-f]{40}` or `"no-vcs"`, timestamp: ISO‑8601, etc.).

**DETERMINISTIC CI CHECKS (one per finding)**  
- **Evidence violation:** CI job builds the crate, runs `cargo test --test provenance_check` where the test calls `provenance::report()` and asserts that every value is a non‑empty string and that the JSON contains exactly the expected keys. Fails if `build.rs` did not populate the vars.  
- **Risk 1 (unverified data):** Same test as above; additionally asserts that none of the fields equal the fallback `"unknown"` (or whichever default you choose) after a clean build.  
- **Risk 2 (stale data):** CI runs two successive builds without source changes; the second build’s provenance `built_at` timestamp must be ≥ the first build’s timestamp (monotonic).  
- **Risk 3 (format validation):** Test extracts each field from `provenance::report()` and ma
