# Burn execution exec-4690af132d8a

- ts: 2026-10-08T20:48:29Z
- lane: nvidia
- task_id: task-8070999099fb
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for canonical in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ef985975a037c4ab
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24362
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4690af132d8a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4690af132d8a.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn nested_array_preserves_order() {
        let v = json!([{"z":1,"a":2}, {"b":3}]);
        let expected = r#"[{"a":2,"z":1},{"b":3}]"#;
        assert_eq!(canonical_any(&v).unwrap(), expected);
    }

    #[test]
    fn large_integer_without_float() {
        let v = json!({"big": 9223372036854775807}); // i64::MAX
        assert_eq!(canonical(&v).unwrap(), r#"{"big":9223372036854775807}"#);
    }

    #[test]
    fn top_level_not_object_err() {
        let v = json!([1,2,3]);
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn float_number_err() {
        let v = json!({"x": 1.0});
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn adversarial_unicode_keys_sorted() {
        let v = json!({"🚀": 1, "a": 2});
        assert_eq!(canonical(&v).unwrap(), r#"{"a":2,"🚀":1}"#);
    }
}
