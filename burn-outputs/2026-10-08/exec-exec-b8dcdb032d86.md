# Burn execution exec-b8dcdb032d86

- ts: 2026-10-08T20:20:37Z
- lane: nvidia
- task_id: task-c66a07431dc6
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for floats_rejected in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 65ad62a72ee949dc
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 9364
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b8dcdb032d86"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b8dcdb032d86.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::*;
    use serde_json::json;

    #[test]
    fn floats_rejected_int_ok() {
        assert!(canonical(&json!({"x": 1})).is_ok());
    }

    #[test]
    fn floats_rejected_zero_float_err() {
        assert!(canonical(&json!({"x": 0.0})).is_err());
    }

    #[test]
    fn floats_rejected_large_int_ok() {
        assert!(canonical(&json!({"x": 9223372036854775807})).is_ok());
    }

    #[test]
    fn floats_rejected_nan_err() {
        assert!(canonical(&json!({"x": f64::NAN})).is_err());
    }

    #[test]
    fn floats_rejected_inf_err() {
        assert!(canonical(&json!({"x": f64::INFINITY})).is_err());
    }

    #[test]
    fn floats_rejected_adversarial_nested() {
        assert!(canonical(&json!({"arr": [1, 2.5, 3]})).is_err());
    }
}
