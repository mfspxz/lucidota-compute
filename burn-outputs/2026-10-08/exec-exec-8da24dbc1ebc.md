# Burn execution exec-8da24dbc1ebc

- ts: 2026-10-08T21:17:57Z
- lane: nvidia
- task_id: task-92be152e62ce
- kind: testgen_rs (round 18)
- objective: generate 6 unit tests for canonical_value in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a104d9bfe8032b0f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20719
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8da24dbc1ebc"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8da24dbc1ebc.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_value {
    use super::*;
    use serde_json::{json, Value, Number};
    use std::collections::Map;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical_value(&v).unwrap(), json!({}));
    }

    #[test]
    fn nested_array_and_object() {
        let v = json!({"arr": [1, true, null, {"x": 2}]});
        let expected = json!({"arr": [1, true, null, {"x": 2}]});
        assert_eq!(canonical_value(&v).unwrap(), expected);
    }

    #[test]
    fn boundary_integers() {
        let max_i64 = std::i64::MAX;
        let min_i64 = std::i64::MIN;
        let v = json!({"max": max_i64, "min": min_i64});
        let expected = json!({"max": max_i64, "min": min_i64});
        assert_eq!(canonical_value(&v).unwrap(), expected);
    }

    #[test]
    fn rejects_floats() {
        assert!(canonical_value(&json!({"x": 3.14})).is_err());
        assert!(canonical_value(&json!({"y": -0.001})).is_err());
    }

    #[test]
    fn rejects_nan_and_inf() {
        let nan = Number::from_f64(f64::NAN).unwrap();
        let inf = Number::from_f64(f64::INFINITY).unwrap();
        let v_nan = Value::Object(Map::from([("nan".to_string(), Value::Number(nan))]));
        let v_inf = Value::Object(Map::from([("inf".to_string(), Value::Number(inf))]));
        assert!(canonical_value(&v_nan).is_err());
        assert!(canonical_value(&v_inf).is_err());
    }

    #[test]
    fn input_not_mutated() {
        let mut original = json!({"b": 2, "a": {"d": 4, "c": 3}});
        let clone = original.clone();
        let _ = canonical_value(&original);
        assert_eq!(original, clone);
    }
}
