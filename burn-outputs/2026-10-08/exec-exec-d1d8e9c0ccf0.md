# Burn execution exec-d1d8e9c0ccf0

- ts: 2026-10-08T21:02:51Z
- lane: nvidia
- task_id: task-4631528e3e10
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for floats_rejected in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 403950b39dfc086b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14270
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d1d8e9c0ccf0"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d1d8e9c0ccf0.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::*;
    use serde_json::json;

    #[test]
    fn rejects_float_with_fraction() {
        assert!(canonical(&json!({"x": 1.5})).is_err());
    }

    #[test]
    fn accepts_integer_values() {
        assert!(canonical(&json!({"x": 42})).is_ok());
        assert!(canonical(&json!({"x": -7})).is_ok());
    }

    #[test]
    fn boundary_zero_and_one() {
        assert!(canonical(&json!({"x": 0})).is_ok());
        assert!(canonical(&json!({"x": 1})).is_ok());
        assert!(canonical(&json!({"x": 0.0})).is_err());
        assert!(canonical(&json!({"x": 1.0})).is_err());
    }

    #[test]
    fn nested_float_causes_error() {
        assert!(canonical(&json!({"a": {"b": 3.14}})).is_err());
        assert!(canonical(&json!({"arr": [1, 2.5, 3]})).is_err());
    }

    #[test]
    fn non_numeric_types_are_ok() {
        assert!(canonical(&json!({"s": "hello"})).is_ok());
        assert!(canonical(&json!({"b": true})).is_ok());
        assert!(canonical(&json!({"n": null})).is_ok());
        assert!(canonical(&json!({"o": {}})).is_ok());
        assert!(canonical(&json!({"a": []})).is_ok());
    }

    #[test]
    fn adversarial_special_floats() {
        let v = json!({"x": 1e308});
        assert!(canonical(&v).is_err());
        let v2 = json!({"x": 1.0000000000000002});
        assert!(canonical(&v2).is_err());
    }
}
