# Burn execution exec-6f13b7d50367

- ts: 2026-10-08T20:07:45Z
- lane: nvidia
- task_id: task-f6d1affed519
- kind: audit_rs (round 0)
- objective: audit lib.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: eefb0e90fa533f01
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 8266
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6f13b7d50367"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6f13b7d50367.txt

## Output excerpt

**PUBLIC API TABLE**  
| Item | Signature | One‑line contract |
|------|-----------|-------------------|
| *none* | – | The file contains only module re‑exports; no `pub fn` or `pub struct` is defined. |

**EVIDENCE VIOLATIONS**  
- No evidence‑related code (claims, provenance tracking, verification hooks) appears in this file. → **N/A** (no lines to cite).

**PANIC SURFACES**  
- The file contains no `unwrap`, `expect`, `panic!`, or `unreachable!` outside of `#[cfg(test)]`. → **N/A** (no lines to cite).

**TOP 3 RISKS**  
1. **Missing core ledger functionality** – The file merely re‑exports sub‑modules; if any of those sub‑modules are incomplete or incorrectly expose unsafe interfaces, the library will inherit those defects. *Remediation*: Ensure each sub‑module (`audit`, `bundle`, `canon`, `envelope`, `ledger`, `model`, `probe`, `time`) provides a fully vetted, safe public API before publishing this crate.  
2. **Lack of documentation on module contracts** – Without inline docs, downstream consumers cannot ascertain the intended invariants of each re‑exported module, increasing misuse risk. *Remediation*: Add module‑level `///` comments summarizing the purpose and safety guarantees of each sub‑module.  
3. **Potential version‑skew between sub‑modules** – If sub‑modules evolve independently, incompatible changes could break the crate’s public contract silently. *Remediation*: Enforce a unified version policy (e.g., a single crate version for all sub‑modules) and run CI checks that verify the public API surface remains stable across updates.
