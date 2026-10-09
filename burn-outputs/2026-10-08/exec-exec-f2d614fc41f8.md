# Burn execution exec-f2d614fc41f8

- ts: 2026-10-08T20:27:30Z
- lane: nvidia
- task_id: task-e099894e7ed9
- kind: audit_rs (round 2)
- objective: audit main.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1feb07f75b653926
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20038
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f2d614fc41f8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f2d614fc41f8.txt

## Output excerpt

**PUBLIC API TABLE**  
| Item | Type | Contract (inputs → outputs, invariants) |
|------|------|------------------------------------------|
| *(none)* | – | The file contains no `pub fn`, `pub struct`, `pub enum`, or `pub const` declarations. All functions and helpers are private to the module. |

**EVIDENCE VIOLATIONS**  
| Location (line) | Description |
|-----------------|-------------|
| 115‑130 (`cmd_add_principle`) | Stores a `principle` record after checking that `evidence_method` is non‑empty, but never verifies that the cited evidence actually exists or conforms to an evidence path. The claim is recorded as “proven” solely on the presence of the field. |
| 174‑190 (`cmd_add_contract`) | Stores a `contract` record after checking that `evidence_requirements` is non‑empty, with no validation that the requirements reference verifiable evidence (e.g., hash, artifact ID). The contract is treated as verified without an evidence check. |

**PANIC SURFACES**  
*No `unwrap`, `expect`, `panic!`, or `unreachable!` appear outside `#[cfg(test)]` in the provided snippet. All fallible operations use `?` or provide defaults (`unwrap_or_default`). Severity: none.*

**TOP 3 RISKS**  
| Rank | Risk | Concrete Remediation |
|------|------|----------------------|
| 1 | **Unverified evidence fields** – `evidence_method` (principles) and `evidence_requirements` (contracts) are accepted as proof without any check that the referenced evidence exists or is valid, allowing false “proven” records. | Add a validation step before `store::append` that looks up the evidence identifier in a trusted evidence store (or at least verifies a non‑empty hash/UUID format). If missing, return `StoreError::Semantic`. |
| 2 | **Silent duplicate‑ID overwrites** – The `kv` helper inserts into a `BTreeMap`, dropping duplicate keys silently; later commands may unintentionally replace an existing principle/contract without warning. | Change `kv` to return a `Result<BTreeMap<…>, ExitCode>` that errors on duplicate keys, or after building the map check `kv.len() == args.len()` and reject with usage error (exit 2). |
| 3 | **Missing referential integrity for `supersedes`** – A principle can list an arbitrary `supersedes` ID that may not exist, breaking the canonical lineage without detection. | In `cmd_add_principle`, after building the map, call `find_id` on the `supersedes` value (if present) and return `StoreError::Semantic` if not found. |

**DETERMINISTIC CI CHECKS (smallest possible)**  
1. **Evidence validation** – Unit test that calls `cmd_add_principle`/`cmd_add_contract` with a valid‑looking `evidence_method`/`evidence_requirements` that does *not* resolve in a mock evidence store; assert the function returns `ExitCode::from(4)`.  
2. **Duplicate‑key detection** – Property‑based test: generate an arg list containing two identical `k=v` pairs (e.g., `["id=x","id=y"]`); run `kv` and assert it returns an error (or that the resulting map length < arg count).  
3. **Supersedes referen
