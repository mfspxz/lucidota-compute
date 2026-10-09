# Burn execution exec-10fb0d205130

- ts: 2026-10-08T20:19:10Z
- lane: nvidia
- task_id: task-1a3a579f563d
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for canonical in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 90c2ba81fed50099
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 9170
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-10fb0d205130"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-10fb0d205130.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), "{}");
    }

    #[test]
    fn canonical_any_preserves_array_order() {
        let v = json!([{"z":1,"a":2}, {"b":3}]);
        let expected = r#"[{"a":2,"z":1},{"b":3}]"#;
        assert_eq!(canonical_any(&v).unwrap(), expected);
    }

    #[test]
    fn large_integer_accepted() {
        let v = json!({"big": 9223372036854775807i64});
        assert!(canonical(&v).is_ok());
    }

    #[test]
    fn float_rejected() {
        assert!(canonical(&json!({"x": 1.5})).is_err());
    }

    #[test]
    fn top_level_non_object_rejected() {
        assert!(canonical(&json!([1,2,3])).is_err());
        assert!(canonical(&json!("hello")).is_err());
        assert!(canonical(&json!(42)).is_err());
        assert!(canonical(&json!(true)).is_err());
        assert!(canonical(&json!(null)).is_err());
    }

    #[test]
    fn adversarial_unicode_and_duplicate_keys() {
        let v = json!({"⚡": {"з": 1, "a": 2}, "a": null});
        let expected = r#"{"⚡":{"a":2,"з":1},"a":null}"#;
        assert_eq!(canonical(&v).unwrap(), expected);
    }
}
