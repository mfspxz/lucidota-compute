# Burn execution exec-42d0bdfe37d5

- ts: 2026-10-08T21:01:32Z
- lane: nvidia
- task_id: task-27953967d99e
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for canonical_value in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ee9a819bbf09a459
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21861
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-42d0bdfe37d5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-42d0bdfe37d5.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_value {
    use super::*;
    use serde_json::json;

    #[test]
    fn test_object_keys_sorted() {
        let v = json!({"z": 1, "a": {"y": 2, "b": 3}, "m": 0});
        let expected = r#"{"a":{"b":3,"y":2},"m":0,"z":1}"#;
        assert_eq!(canonical(&v).unwrap(), expected);
    }

    #[test]
    fn test_array_order_preserved() {
        let v = json!([{"b": 2, "a": 1}, {"d": 4, "c": 3}]);
        let expected = r#"[{"a":1,"b":2},{"c":3,"d":4}]"#;
        assert_eq!(canonical(&v).unwrap(), expected);
    }

    #[test]
    fn test_empty_containers_and_primitives() {
        let v = json!({
            "empty_obj": {},
            "empty_arr": [],
            "null": null,
            "bool": true,
            "string": "hello",
            "int": -42
        });
        let expected = r#"{"empty_arr":[],"empty_obj":{},"bool":true,"int":-42,"null":null,"string":"hello"}"#;
        assert_eq!(canonical(&v).unwrap(), expected);
    }

    #[test]
    fn test_float_rejected() {
        assert!(canonical(&json!({"x": 1.5})).is_err());
    }

    #[test]
    fn test_float_integral_rejected() {
        // Even if the fractional part is zero, it's still an f64 and must be rejected.
        assert!(canonical(&json!({"x": 2.0})).is_err());
    }

    #[test]
    fn test_adversarial_string_with_null_character() {
        // JSON permits the escaped null character \u0000.
        let v = json!({"bad": "a\u0000b"});
        // The function should walk the string without panicking.
        let res = canonical(&v).expect("canonical should succeed on valid JSON");
        // The null char is preserved in the canonical string.
        assert_eq!(res, r#"{"bad":"a\u0000b"}"#);
    }
}
