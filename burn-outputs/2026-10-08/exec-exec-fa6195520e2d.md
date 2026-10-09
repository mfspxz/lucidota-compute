# Burn execution exec-fa6195520e2d

- ts: 2026-10-08T20:27:15Z
- lane: nvidia
- task_id: task-652660947f04
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for floats_rejected in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 28d33e2673a87f97
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20659
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fa6195520e2d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fa6195520e2d.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::*;
    use serde_json::json;

    #[test]
    fn happy_path_zero() {
        assert!(canonical(&json!({"x": 0})).is_ok());
    }

    #[test]
    fn happy_path_positive() {
        assert!(canonical(&json!({"x": 123})).is_ok());
    }

    #[test]
    fn happy_path_large() {
        assert!(canonical(&json!({"x": i64::MAX})).is_ok());
    }

    #[test]
    fn error_path_simple_float() {
        assert!(canonical(&json!({"x": 1.5})).is_err());
    }

    #[test]
    fn error_path_nested_float() {
        assert!(canonical(&json!({"a": {"b": 2.5}})).is_err());
    }

    #[test]
    fn adversarial_deep_nested_float() {
        let mut v = json!({"x": 0.0});
        for _ in 0..100 {
            v = json!({"inner": v});
        }
        assert!(canonical(&v).is_err());
    }
}
