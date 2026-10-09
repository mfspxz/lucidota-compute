# Burn execution exec-39e9e2c70a16

- ts: 2026-10-08T20:51:01Z
- lane: nvidia
- task_id: task-21af9e50726b
- kind: audit_rs (round 9)
- objective: audit indy-reads lib.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f2c55cdfedc625b2
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20172
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-39e9e2c70a16"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-39e9e2c70a16.txt

## Output excerpt

**PUBLIC API TABLE**  
| Item | Line(s) | Contract (inputs → outputs, invariant) |
|------|---------|----------------------------------------|
| `provenance::report()` | 23‑33 | `() → serde_json::Value` – returns a JSON object containing build‑time metadata (`service`, `version`, `commit`, `branch`, `dirty_worktree`, `rustc`, `built_at`). Invariant: the binary was compiled with `build.rs` setting the corresponding `INDY_BUILD_*` and `CARGO_PKG_VERSION` env vars; missing vars cause a compile‑time error. |
| `provenance::vcs_clean()` | 36‑38 | `() → bool` – returns `true` iff `INDY_BUILD_COMMIT` ≠ `"no-vcs"` **and** `INDY_BUILD_DIRTY` ≠ `"true"`. Invariant: the build script populates these vars accurately; the function assumes the values are exactly the strings set by the script. |

**EVIDENCE VIOLATIONS**  
- None. The module’s comments describe provenance as “baked in by build.rs”; the evidence path is the compile‑time embedding via `env!` macros, which is verifiable at build time.

**PANIC SURFACES**  
- None. No `unwrap`, `expect`, `panic!`, or `unreachable!` appear outside `#[cfg(test)]`.

**TOP 3 RISKS**  

| # | Risk | Location | Remediation |
|---|------|----------|-------------|
| 1 | **Unsigned provenance** – An attacker could replace the binary and still report fabricated provenance because the JSON is not cryptographically protected. | `provenance::report()` (lines 23‑33) | Add a build step that signs the JSON with a private key (e.g., using `ring` or `signature` crate) and embed the signature; at runtime, verify the signature against a known public key before trusting the data. |
| 2 | **Fragile string comparison in `vcs_clean`** – Relies on exact env‑var values (`"true"`, `"no-vcs"`). A typo or case‑mismatch in `build.rs` yields incorrect results. | `provenance::vcs_clean()` (lines 36‑38) | Normalize the values before comparison: convert to lowercase and trim whitespace, or change the build script to emit a dedicated boolean env var (e.g., `INDY_BUILD_IS_CLEAN`). |
| 3 | **Overly public API** –
