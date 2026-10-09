# Burn execution exec-731c2b9f6093

- ts: 2026-10-08T20:35:39Z
- lane: nvidia
- task_id: task-5f0771c2a2c4
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for keys_sorted_no_whitespace in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: fb9a0dc159dcc9ed
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23615
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-731c2b9f6093"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-731c2b9f6093.txt

## Output excerpt

#[cfg(test)]
mod tests_keys_sorted_no_whitespace {
    use super::*;
    use serde_json::json;

    #[test]
    fn simple_sorted_keys() {
        let v = json!({ "c": 1, "a": 2, "b": 3 });
        assert_eq!(keys_sorted_no_whitespace(&v
