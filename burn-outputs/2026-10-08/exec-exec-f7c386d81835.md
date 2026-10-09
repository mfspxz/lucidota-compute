# Burn execution exec-f7c386d81835

- ts: 2026-10-08T20:53:01Z
- lane: nvidia
- task_id: task-2f409a8fafe8
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for floats_rejected in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c7cb7d17d1847691
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16012
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f7c386d81835"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f7c386d81835.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::*;
    use serde_json::{json, Map, Number, Value};

    #[test]
    fn happy_path_integer() {
        assert!(canonical(&json!({"x": 42})).is_ok());
    }

    #[test]
    fn happy_path_boolean() {
        assert!(canonical(&json!({"flag": false})).is_ok());
    }

    #[test]
    fn happy_path_string_and_null() {
        assert!(canonical(&json!({"msg": "hi", "empty": null})).is_ok());
    }

    #[test]
    fn boundary_empty_object() {
        assert!(canonical(&json!({})).is_ok());
    }

    #[test]
    fn boundary_nested_no_floats() {
        assert!(canonical(&json!({"a": {"b": [1, 2, 3]}})).is_ok());
    }

    #[test]
    fn boundary_max_i64() {
        assert!(canonical(&json!({"big": 9_223_372_036_854_775_807i64})).is_ok());
    }

    #[test]
    fn error_path_float_direct() {
        assert!(canonical(&json!({"x": 1.5})).is_err());
    }

    #[test]
    fn error_path_float_in_array() {
        assert!(canonical(&json!({"arr": [1, 2.0, 3]})).is_err());
    }

    #[test]
    fn adversarial_float_encoded_as_integer_number() {
        // Build a Value where the Number variant is F64 but holds an integer value.
        let mut m = Map::new();
        m.insert(
            "x".to_string(),
            Value::Number(Number::from_f64(1.0).expect("1.0 is a valid f64")),
        );
        let v = Value::Object(m);
        assert!(canonical(&v).is_err(), "float disguised as integer should be rejected");
    }
}
