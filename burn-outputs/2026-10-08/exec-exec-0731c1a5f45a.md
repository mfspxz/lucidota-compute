# Burn execution exec-0731c1a5f45a

- ts: 2026-10-08T20:25:48Z
- lane: nvidia
- task_id: task-17ac3b1d65eb
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for floats_rejected in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3d443d0d2c33eb72
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12362
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0731c1a5f45a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0731c1a5f45a.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::*;
    use serde_json::json;
    use std::panic;

    #[test]
    fn happy_path_int_zero() {
        assert!(canonical(&json!(0)).is_ok());
    }

    #[test]
    fn happy_path_bool() {
        assert!(canonical(&json!(true)).is_ok());
        assert!(canonical(&json!(false)).is_ok());
    }

    #[test]
    fn happy_path_boundary_large_int() {
        assert!(canonical(&json!(9_223_372_036_854_775_807i64)).is_ok());
    }

    #[test]
    fn error_path_positive_float() {
        assert!(canonical(&json!(1.5)).is_err());
    }

    #[test]
    fn error_path_negative_float() {
        assert!(canonical(&json!(-2.3)).is_err());
    }

    #[test]
    fn adversarial_deep_nesting_no_panic() {
        let mut v = json!(null);
        for _ in 0..1000 {
            v = json!({"x": v});
        }
        let result = panic::catch_unwind(|| canonical(&v));
        assert!(result.is_ok(), "canonical panicked on deep nesting");
    }
}
