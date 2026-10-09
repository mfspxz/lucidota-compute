# Burn execution exec-0bd3290618cf

- ts: 2026-10-08T20:58:11Z
- lane: nvidia
- task_id: task-627a4365f584
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for floats_rejected in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c10606678c011d6b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12104
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0bd3290618cf"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0bd3290618cf.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::*;
    use serde_json::json;

    #[test]
    fn test_integer_values_ok() {
        assert!(canonical(&json!({"x": 0})).is_ok());
        assert!(canonical(&json!({"x": -42})).is_ok());
        assert!(canonical(&json!({"x": 999_999_999})).is_ok());
    }

    #[test]
    fn test_mixed_non_float_types_ok() {
        let v = json!({
            "flag": true,
            "text": "hello",
            "empty": null,
            "numbers": [1, 2, 3],
            "nested": {"a": 5, "b": false}
        });
        assert!(canonical(&v).is_ok());
    }

    #[test]
    fn test_boundary_large_integer_ok() {
        assert!(canonical(&json!({"x": i64::MAX})).is_ok());
        assert!(canonical(&json!({"x": i64::MIN})).is_ok());
    }

    #[test]
    fn test_float_nan_err() {
        // NaN cannot be directly expressed in json! macro; use raw JSON string.
        let v = serde_json::from_str(r#"{"x": NaN}"#).expect("valid JSON");
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn test_float_inf_err() {
        let v = serde_json::from_str(r#"{"x": Infinity}"#).expect("valid JSON");
        assert!(canonical(&v).is_err());
        let v2 = serde_json::from_str(r#"{"x": -Infinity}"#).expect("valid JSON");
        assert!(canonical(&v2).is_err());
    }

    #[test]
    fn test_adversarial_deep_nested_float_err() {
        // Build a deep nesting of 1000 levels, with a float at the leaf.
        let mut leaf = json!(1.5);
        for _ in 0..1000 {
            leaf = json!({"inner": leaf});
        }
        assert!(canonical(&leaf).is_err());
    }
}
