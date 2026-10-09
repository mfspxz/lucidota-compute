# Burn execution exec-cf843baf7747

- ts: 2026-10-08T20:40:21Z
- lane: nvidia
- task_id: task-c3681c80f24c
- kind: audit_rs (round 6)
- objective: audit main.rs: public API table, evidence violations, panic surfaces, top-3 risks
- task_class: debugging value: 0.8
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f672e4ae661f1c1c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15662
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-cf843baf7747"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-cf843baf7747.txt

## Output excerpt

**PUBLIC API TABLE**  
| Item | Type | Contract (inputs → outputs, invariants) |
|------|------|------------------------------------------|
| *(none)* | – | The file contains only `fn` items; no `pub fn` or `pub struct` is exported. |

**EVIDENCE VIOLATIONS** – places where a claim could be recorded as *PROVEN*/*verified* without an accompanying evidence path (i.e., the stored record lacks a verifiable link to the evidence that justifies it).  
| Location (approx. line) | Code fragment | Why it is an evidence gap |
|--------------------------|---------------|----------------------------|
| 71 – 73 | `m.insert("severity".into(), json!(severity));` | `severity` is stored but never checked against the allowed values (`advisory|required|non_negotiable`). A principle could be marked “required” without any evidence that the severity claim is verified. |
| 78 – 80 | `m.insert("evidence_method".into(), json!(evidence_method));` | The field records *how* evidence should be gathered, but the actual evidence (e.g., a hash, signature, or attestation) is never stored or referenced. Thus the principle’s compliance claim has no proof. |
| 115 – 117 | `m.insert("determinism".into(), json!(determinism));` | Same pattern for contracts: the determinism claim is stored without any evidence (e.g., a purity proof or test suite) that the contract truly satisfies it. |
| 124 – 126 | `m.insert("version".into(), json!(version));` | Version is recorded but no evidence (e.g., a signed release artifact) ties the version to the actual code. |
| 130 – 132 | `m.insert("evidence_requirements".into(), json!(evidence_requirements));` | The field lists what evidence is needed, yet the store never records that those requirements have been satisfied. |

**PANIC SURFACES** – all `unwrap`, `expect`, `panic!`, `unreachable!` outside `#[cfg(test)]`.  
| Location (line) | Expression | Severity | One‑line fix |
|-----------------|------------|----------|--------------|
| *(none)* | – | – | The code uses only `unwrap_or`, `unwrap_or_default`, `and_then(...).unwrap_or("")`, and `?` propagation; none can panic. No panic surfaces found. |

**TOP 3 RISKS**  

| Rank | Risk | Concrete remediation |
|------|------|----------------------|
| 1 | **Missing validation of enum‑like fields** (`severity`, `determinism`, `status`, etc.) allows invalid values to be persisted, leading to later semantic failures (exit 4) or silent mis‑interpretation. | Add a validation step before inserting each field: e.g., `match severity.as_str() { "advisory" | "required" | "non_negotiable" => (), _ => return ExitCode::from(4); }`. Do the same for `determinism`, `status`, and any other closed‑set fields. |
| 2 | **Evidence fields stored without actual evidence** (`evidence_method`, `evidence_requirements`, `version`, etc.) creates a audit trail that claims compliance but provides no verifiable proof, violating the proof‑ledger’s purpose. | Extend the `add‑*` commands to require an explicit evidence artifact (e.g., a hash
