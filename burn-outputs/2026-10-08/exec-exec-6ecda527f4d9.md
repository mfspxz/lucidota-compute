# Burn execution exec-6ecda527f4d9

- ts: 2026-10-08T20:54:34Z
- lane: nvidia
- task_id: task-30a85a5fac42
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for ok in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a4d860b002cd03d7
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18967
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6ecda527f4d9"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6ecda527f4d9.txt

## Output excerpt

#[cfg(test)]
mod tests_ok {
    use super::{Report, integrity, semantics};
    use serde_json::{Map, Value};

    fn make_entry(
        kind: &str,
        schema: &str,
        prev_hash: &str,
        hash: &str,
        recorded_at: &str,
        actor: Option<&str>,
        claim_id: Option<&str>,
        state: Option<&str>,
    ) -> Map<String
