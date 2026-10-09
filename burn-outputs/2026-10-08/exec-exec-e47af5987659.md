# Burn execution exec-e47af5987659

- ts: 2026-10-08T20:35:33Z
- lane: nvidia
- task_id: task-399be56b87cb
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for floats_rejected in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ebadb56049676d11
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15930
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e47af5987659"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e47af5987659.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::*;
    use serde_json::json;

    #[test]
    fn test_int_ok() {
        assert!(canonical(&json!({"x": 42})).is_ok());
    }

    #[test]
    fn test_bool_ok() {
        assert!(canonical(&json!({"x": true})).is_ok());
    }

    #[test]
    fn test_large_int_ok() {
        assert!(canonical(&json!({"x": 9_007_199_254_740_991_i64})).is_ok());
    }

    #[test]
    fn test_pos_float_err() {
        assert!(canonical(&json!({"x": 1.5})).is_err());
    }

    #[test]
    fn test_neg_float_err() {
        assert!(canonical(&json!({"x": -2.5})).is_err());
    }

    #[test]
    fn test_nested_float_err() {
        assert!(canonical(&json!({"arr": [1.5]})).is_err());
    }
}
