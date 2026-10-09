# Burn execution exec-761cd7e8184e

- ts: 2026-10-08T20:48:27Z
- lane: nvidia
- task_id: task-08f2bd6f4969
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for floats_rejected in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 75a573a03297a676
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14475
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-761cd7e8184e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-761cd7e8184e.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::canonical;
    use serde_json::json;

    #[test]
    fn integer_values_are_accepted() {
        assert!(canonical(&json!({"x": 42})).is_ok());
    }

    #[test]
    fn zero_is_accepted() {
        assert!(canonical(&json!({"x": 0})).is_ok());
    }

    #[test]
    fn negative_integer_is_accepted() {
        assert!(canonical(&json!({"x": -7})).is_ok());
    }

    #[test]
    fn fractional_floats_are_rejected() {
        assert!(canonical(&json!({"x": 1.5})).is_err());
        assert!(canonical(&json!({"x": -2.3})).is_err());
    }

    #[test]
    fn special_floats_are_rejected() {
        assert!(canonical(&json!({"x": f64::NAN})).is_err());
        assert!(canonical(&json!({"x": f64::INFINITY})).is_err());
        assert!(canonical(&json!({"x": f64::NEG_INFINITY})).is_err());
    }

    #[test]
    fn adversarial_nested_float_causes_error_without_panic() {
        let value = json!({
            "a": {
                "b": [1, 2, 3.0]
            }
        });
        let result = canonical(&value);
        assert!(result.is_err(), "Expected error for nested float, got {:?}", result);
    }
}
