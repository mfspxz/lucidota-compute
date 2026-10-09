# Burn execution exec-f22cd6084051

- ts: 2026-10-08T20:49:46Z
- lane: nvidia
- task_id: task-f215ac74e01f
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for floats_rejected in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 15a8a04097e18e2f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15562
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f22cd6084051"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f22cd6084051.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::*;
    use serde_json::json;

    #[test]
    fn rejects_non_integer_floats() {
        assert!(canonical(&json!({"x": 1.5})).is_err());
    }

    #[test]
    fn accepts_integer_valued_floats_zero() {
        // 0.0 and -0.0 are considered integer-valued and should be accepted
        assert!(canonical(&json!({"x": 0.0})).is_ok());
        assert!(canonical(&json!({"x": -0.0})).is_ok());
    }

    #[test]
    fn accepts_large_integer_as_float() {
        // Large numbers that are exactly representable as integers in f64
        assert!(canonical(&json!({"x": 9_007_199_254_740_992.0})).is_ok()); // 2^53
        assert!(canonical(&json!({"x": -9_007_199_254_740_992.0})).is_ok());
    }

    #[test]
    fn rejects_nan() {
        // NaN cannot be serialized in JSON, but we construct it via serde_json::Value::Number?
        // Using a raw f64 NaN inside json! will produce null; instead we test via a custom builder.
        let mut map = serde_json::Map::new();
        map.insert("x".to_string(), serde_json::Value::Number(serde_json::Number::from_f64(0.0/0.0).unwrap()));
        let v = serde_json::Value::Object(map);
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn rejects_infinity() {
        let mut map = serde_json::Map::new();
        map.insert("x".to_string(), serde_json::Value::Number(serde_json::Number::from_f64(1.0/0.0).unwrap()));
        let v = serde_json::Value::Object(map);
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nested_float() {
        // Build a deeply nested structure where a float appears at depth 1000
        let mut v = json!({"x": 1.0});
        for _ in 0..1000 {
            v = json!({"a": v});
        }
        // The innermost value is still a float 1.0 (integer-valued) -> should be accepted
        assert!(canonical(&v).is_ok());
        // Now replace the innermost float with a non-integer float
        let mut v_bad = json!({"x": 1.5});
        for _ in 0..1000 {
            v_bad = json!({"a": v_bad});
        }
        assert!(canonical(&v_bad).is_err());
    }
}
