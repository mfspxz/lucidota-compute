# Burn execution exec-0612934ccad3

- ts: 2026-10-08T20:32:31Z
- lane: nvidia
- task_id: task-a6f8b3cc6c8b
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for keys_sorted_no_whitespace in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8500656875502144
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 29359
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0612934ccad3"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0612934ccad3.txt

## Output excerpt

#[cfg(test)]
mod tests_keys_sorted_no_whitespace {
    use super::*;
    use serde_json::json;
    use serde_json::Map;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn single
