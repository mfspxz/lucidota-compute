# Burn execution exec-01953172a6ef

- ts: 2026-10-08T20:54:21Z
- lane: nvidia
- task_id: task-664bbc0576e3
- kind: audit_rs (round 10)
- objective: audit indy-reads lib.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f1e6e5b17541f350
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24820
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-01953172a6ef"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-01953172a6ef.txt

## Output excerpt

**PUBLIC API TABLE**

| Item | Line(s) | Contract (inputs → outputs, invariants) |
|------|---------|------------------------------------------|
| `provenance::report()` | 22‑32 | `() → serde_json::Value` – returns a JSON object with fields `service`, `version`, `commit`, `branch`, `dirty_worktree`, `rustc`, `built_at`. Invariant: the values reflect the build‑time environment variables set by `build.rs`; assumes those vars are present and correctly formatted. |
| `provenance::vcs_clean()` | 35‑37 | `() → bool` – returns `true` iff `INDY_BUILD_COMMIT != "no-vcs"` **and** `INDY_BUILD_DIRTY != "true"`. Invariant: accurately indicates a real VCS commit with a clean working tree, assuming the env vars are set as described by the build script. |

*No other `pub fn` or `pub struct` appear in this file.*

---

**EVIDENCE VIOLATIONS** (claims recorded as PROVEN/verified without an evidential path)

- **Lines 25‑30**: The `report()` function reads `env!` macros for `CARGO_PKG_VERSION`, `INDY_BUILD_COMMIT`, `INDY_BUILD_BRANCH`, `INDY_BUILD_DIRTY`, `INDY_BUILD_RUSTC`, `INDY_BUILD_TS` and places them directly into the JSON. No validation is performed that these variables are non‑empty, well‑formed (e.g., version follows semver, commit is a hex hash, timestamp is ISO‑8601), or that they actually originate from the source repository. Thus the claim “the binary carries its source identity” lacks an evidence path confirming the correctness of these values.  
- **Line 36**: `vcs_clean()` assumes `INDY_BUILD_DIRTY` is exactly the string `"true"` when dirty; any other value (including empty) is treated as clean, weakening the evidence that the worktree is truly clean.

---

**PANIC SURFACES**  
*No `unwrap`, `expect`, `panic!`, or `unreachable!` outside `#[cfg(test)]` are present in this file.*  

---

**TOP 3 RISKS**

| Rank | Risk | Concrete Remediation |
|------|------|-----------------------|
| 1 | **Unvalidated provenance fields** – empty or malformed env vars produce misleading JSON, breaking the trust chain. | Add runtime validation in `report()` (or a helper) that panics (or returns an error) if any required field is empty or does not match expected regexes (e.g., commit: `^[0-9a-f]{40}$`). |
| 2 | **Incorrect dirty‑tree detection** – `vcs_clean()` treats any value not equal to `"true"` as clean, allowing a dirty tree to be reported as clean. | Change the check to `env!("INDY_BUILD_DIRTY") == "false"` (or parse as bool) and ensure the build script only emits `"true"`/`"false"`. |
| 3 | **Reliance on build script correctness** – if `build.rs` fails to set an env var, compilation fails, but a mis‑configured script could set placeholder values (e.g., `"no-vcs"` for commit) that still compile, giving a false sense of provenance. | In `report()`, verify that `commit != "no-vcs"` and that `version` matches `CARGO_PKG_VERSION` from Cargo.toml; emit a compile‑time `cfg(!(...))` error or a runtime error if checks fail. |

---

**ROUND 2 – ADVERSARIAL RE‑PASS**  
*Wea
