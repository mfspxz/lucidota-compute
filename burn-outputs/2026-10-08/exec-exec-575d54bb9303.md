# Burn execution exec-575d54bb9303

- ts: 2026-10-08T20:13:16Z
- lane: nvidia
- task_id: task-d72778d17b6c
- kind: audit_rs (round 0)
- objective: audit lib.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: dcf65c51533e191b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13446
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-575d54bb9303"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-575d54bb9303.txt

## Output excerpt

**PUBLIC API TABLE**  
| Item | Signature | Contract (inputs → outputs, invariants) |
|------|-----------|------------------------------------------|
| *none* | – | The file contains only `pub mod` re‑exports; no `pub fn` or `pub struct` is defined directly in `lib.rs`. |

**EVIDENCE VIOLATIONS**  
- No evidence‑recording code (e.g., calls to a ledger‑API, `assert!` with provenance, or logging of `PROVEN`) appears in this file. Consequently there are no places where a claim could be marked as PROVEN without an accompanying evidence path.  

**PANIC SURFACES**  
- No `unwrap`, `expect`, `panic!`, or `unreachable!` macros occur outside `#[cfg(test)]` in this file. Hence there are zero panic surfaces to report.  

**TOP 3 RISKS**  

| # | Risk (location) | Why it matters | Concrete remediation |
|---|-----------------|----------------|----------------------|
| 1 | **Limited ergonomics** – users must import via `canon::cjson::…`, `canon::context::…`, etc. (lines 4‑7) | Forces downstream crates to know the internal module layout, increasing boilerplate and coupling to internal structure. | Add `pub use` re‑exports at the top of `lib.rs` (e.g., `pub use self::cjson::*; pub use self::context::*; …`) so the canonical types/functions are available directly under `canon::`. |
| 2 | **Missing documentation for submodules** – no `#[doc = "…"]` or inline comments describing what each submodule provides (lines 4‑7) | Consumers cannot quickly ascertain the purpose of `cjson`, `context`, `store`, or `time` without opening each file, hindering adoption and correct usage. | Add module‑level doc comments (e.g., `//! JSON canonicalisation utilities.` above `pub mod cjson;`) summarising each submodule’s responsibility. |
| 3 | **No version or feature gating** – the crate exposes all submodules unconditionally (lines 4‑7) | If future breaking changes are introduced in a submodule, downstream users cannot opt‑in to stable APIs, raising the risk of silent breakage. | Define feature flags in `Cargo.toml` (e.g., `[features] default = ["cjson", "context", "store", "time"]; cjson = [...]; …`) and conditionally expose modules with `#[cfg(feature = "cjson")] pub mod cjson;` etc. |
