# Burn execution exec-2df5d563db6e

- ts: 2026-10-08T20:41:03Z
- lane: nvidia
- task_id: task-307f7eb8c415
- kind: audit_rs (round 6)
- objective: audit indy-reads governor.rs: API table, evidence violations, panic surfaces
- task_class: debugging value: 0.72
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 457bfd0cad1a6464
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22731
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2df5d563db6e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2df5d563db6e.txt

## Output excerpt

**PUBLIC API TABLE**

| Item | Contract (inputs → outputs, invariants) |
|------|------------------------------------------|
| `pub struct AiProposal` | Holds an LLM‑generated proposal. Fields: `intent`, `claim`, `hypothesis`, `requested_action`, `response_style`, plus smuggle‑prone fields `authority`, `verified`, `execute`, `claim_status`. **Invariant:** the smuggle fields may be present but are ignored by the governor. |
| `pub fn AiProposal::sanitize(self) -> (Self, Vec<String>)` | Strips authority‑bearing options (`authority`, `verified`,
