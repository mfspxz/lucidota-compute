# Burn execution exec-fae47c6785e9

- ts: 2026-10-08T20:22:38Z
- lane: nvidia
- task_id: task-2af48a8fec02
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for floats_rejected in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 37f1daaae61c5a05
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15231
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fae47c6785e9"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fae47c6785e9.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::*;
    use serde_json::json;
    use serde::Serialize;

    #[test]
    fn floats_rejected_happy_integers() {
        assert!(canonical(&json!({"a": 42, "b": -7})).is_ok());
    }

    #[test]
    fn floats_rejected_boundary_large_int() {
        assert!(canonical(&json!({"big": 9_007_199_254_740_991_i64})).is_ok());
    }

    #[test]
    fn floats_rejected_boundary_zero_float() {
        assert!(canonical(&json!({"zero": 0.0})).is_err());
    }

    #[test]
    fn floats_rejected_error_nested_array() {
        assert!(canonical(&json!({"arr": [1, 2.5, 3]})).is_err());
    }

    #[test]
    fn floats_rejected_error_float_in_object_value() {
        assert!(canonical(&json!({"obj": {"inner": 3.14}})).is_err());
    }

    #[test]
    fn floats_rejected_adversarial_custom_newtype() {
        #[derive(Serialize)]
        struct Evil(f64);
        impl Evil {
            fn new(v: f64) -> Self { Evil(v) }
        }
        let evil = Evil::new(1.5);
        assert!(canonical(&json!({"bad": evil})).is_err());
    }
}
