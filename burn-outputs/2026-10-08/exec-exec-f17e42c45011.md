# Burn execution exec-f17e42c45011

- ts: 2026-10-08T20:42:00Z
- lane: nvidia
- task_id: task-0120f46e98bf
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for canonical_any in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1b72867fa7e12925
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21680
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f17e42c45011"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f17e42c45011.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_any {
    use super::*;
    use serde_json::json;
    use serde_json::Map;

    #[test]
    fn simple_object_keys_sorted() {
        let v = json!({ "z": 1, "a": 2 });
        assert_eq!(canonical_any(&v).unwrap(), r#"{"a":2,"z":1}"#);
    }

    #[test]
    fn nested_structure_preserves_order() {
        let v = json!({
            "c": [3, 1, 2],
            "a": { "x": 9, "y": 8 },
            "b": null
        });
        let expected = r#"{"a":{"x":9,"y":8},"b":null,"c":[3,1,2]}"#;
        assert_eq!(canonical_any(&v).unwrap(), expected);
    }

    #[test]
    fn boundary_empty_and_primitives() {
        assert_eq!(canonical_any(&json!({})).unwrap(), r#"{}"#);
        assert_eq!(canonical_any(&json!([])).unwrap(), r#"[]"#);
        assert_eq!(canonical_any(&json!(null)).unwrap(), r#"null"#);
        assert_eq!(canonical_any(&json!(true)).unwrap(), r#"true"#);
        assert_eq!(canonical_any(&json!(42)).unwrap(), r#"42"#);
        assert_eq!(canonical_any(&json!(9223372036854775807i64)).unwrap(), r#"9223372036854775807"#);
    }

    #[test]
    fn rejects_floats_and_non_finite_numbers() {
        assert!(canonical_any(&json!({ "x": 1.5 })).is_err());
        assert!(canonical_any(&json!({ "x": 0.0 })).is_err());
        assert!(canonical_any(&json!({ "x": f64::NAN })).is_err());
        assert!(canonical_any(&json!({ "x": f64::INFINITY })).is_err());
        assert!(canonical_any(&json!({ "x": f64::NEG_INFINITY })).is_err());
    }

    #[test]
    fn adversarial_deep_nesting_and_special_keys() {
        // Deep nesting: 1000 levels of arrays.
        let mut v = json!(null);
        for _ in 0..1000 {
            v = json!([v]);
        }
        assert!(canonical_any(&v).is_ok());

        // Keys with null bytes and Unicode.
        let mut map = Map::new();
        map.insert("a\0b".to_string(), json!(1));
        map.insert("a".to_string(), json!(2));
        let v2 = json!(map);
        let out = canonical_any(&v2).unwrap();
        assert_eq!(out, r#"{"a":2,"a\u0000b":1}"#);
    }
}
