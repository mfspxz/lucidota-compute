# Burn execution exec-1d9e9fdaabc5

- ts: 2026-10-08T20:32:22Z
- lane: nvidia
- task_id: task-df20b9ee3672
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for floats_rejected in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e88aa98836caafcb
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18793
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1d9e9fdaabc5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1d9e9fdaabc5.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::*;
    use serde_json::json;

    #[test]
    fn test_integer_accepted() {
        assert!(canonical(&json!({"x": 42})).is_ok());
    }

    #[test]
    fn test_zero_integer_accepted() {
        assert!(canonical(&json!({"x": 0})).is_ok());
    }

    #[test]
    fn test_large_integer_accepted() {
        assert!(canonical(&json!({"x": 9_223_372_036_854_775_807i64})).is_ok());
    }

    #[test]
    fn test_float_rejected() {
        assert!(canonical(&json!({"x": 1.5})).is_err());
    }

    #[test]
    fn test_float_in_array_rejected() {
        assert!(canonical(&json!({"arr": [1.0, 2]})).is_err());
    }

    #[test]
    fn test_adversarial_nested_float_rejected() {
        // Deeply nested float to stress propagation of rejection
        let deep = json!({
            "level1": {
                "level2": {
                    "level3": {
                        "value": 3.14
                    }
                }
            }
        });
        assert!(canonical(&deep).is_err());
    }
}
