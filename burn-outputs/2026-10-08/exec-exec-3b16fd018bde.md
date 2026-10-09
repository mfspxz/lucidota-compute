# Burn execution exec-3b16fd018bde

- ts: 2026-10-08T20:38:45Z
- lane: nvidia
- task_id: task-45619cb2cdf3
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for floats_rejected in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1ecc69fec1d2c0c9
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14182
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3b16fd018bde"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3b16fd018bde.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::*;

    #[test]
    fn integer_accepted() {
        assert!(canonical(&json!({ "x": 42 })).is_ok());
    }

    #[test]
    fn zero_accepted() {
        assert!(canonical(&json!({ "x": 0 })).is_ok());
    }

    #[test]
    fn large_int_accepted() {
        assert!(canonical(&json!({ "x": i64::MAX })).is_ok());
    }

    #[test]
    fn float_nan_rejected() {
        assert!(canonical(&json!({ "x": f64::NAN })).is_err());
    }

    #[test]
    fn float_inf_rejected() {
        assert!(canonical(&json!({ "x": f64::INFINITY })).is_err());
    }

    #[test]
    fn adversarial_nested_floats() {
        let v = json!({
            "a": [1.0, 2, { "b": 3.5 }],
            "c": { "d": -0.0 }
        });
        assert!(canonical(&v).is_err());
    }
}
