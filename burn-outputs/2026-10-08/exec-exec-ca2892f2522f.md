# Burn execution exec-ca2892f2522f

- ts: 2026-10-08T21:09:50Z
- lane: nvidia
- task_id: task-86c56610a0b5
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for floats_rejected in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 84a3801d165f56d5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 39945
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ca2892f2522f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ca2892f2522f.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::*;
    use serde_json::{Map, Number, Value};

    #[test]
    fn test_floats_rejected_basic() {
        assert!(canonical(&json!({"x": 1.5})).is_err());
    }

    #[test]
    fn test_integers_accepted() {
        assert!(canonical(&json!({"x": 42})).is_ok());
        assert!(canonical(&json!({"x": 0})).is_ok());
        assert!(canonical(&json!({"x": -7})).is_ok());
    }

    #[test]
    fn test_boundary_float_values() {
        assert!(canonical(&json!({"x": 1.0})).is_err());
        assert!(canonical(&json!({"x": -0.0})).is_err());
        assert!(canonical(&json!({"x": 1e3})).is_err());
    }

    #[test]
    fn test_special_floats_rejected() {
        assert!(canonical(&json!({"x": f64::NAN})).is_err());
        assert!(canonical(&json!({"x": f64::INFINITY})).is_err());
        assert!(canonical(&json!({"x": f64::NEG_INFINITY})).is_err());
    }

    #[test]
    fn test_nested_float_error() {
        let v = json!({"outer": {"inner": 3.14}});
        assert!(canonical(&v).is_err());
        let v2 = json!({"arr": [1, 2.5, 3]});
        assert!(canonical(&v2).is_err());
    }

    #[test]
    fn test_adversarial_hostile_number_construction() {
        let num = Number::from_f64(1.5).expect("finite");
        let mut map = Map::new();
        map.insert("x".to_string(), Value::Number(num));
        let v = Value::Object(map);
        assert!(canonical(&v).is_err());
    }
}
