# Burn execution exec-aaab591a2be1

- ts: 2026-10-08T20:13:00Z
- lane: nvidia
- task_id: task-7ed058eb0c73
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for canonical in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4251c4cc2c5466cf
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19276
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-aaab591a2be1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-aaab591a2be1.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical {
    use super::*;
    use serde_json::json;

    #[test]
    fn canonical_empty_object() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn canonical_nested_arrays_and_objects() {
        let v = json!({
            "c": [{"z": 1, "a": 2}],
            "a": {"x": 9, "m": {"y": 3, "b": 4}},
            "b": null
        });
        let expected = r#"{"a":{"m":{"b":4,"y":3},"x":9},"b":null,"c":[{"a":2,"z":1}]}"#;
        assert_eq!(canonical(&v).unwrap(), expected);
    }

    #[test]
    fn canonical_preserves_primitive_types() {
        let v = json!({
            "bool": true,
            "null": null,
            "string": "hello\\nworld",
            "int": -42,
            "uint": 123456789012345
        });
        let expected = r#"{"bool":true,"int":-42,"null":null,"string":"hello\nworld","uint":123456789012345}"#;
        assert_eq!(canonical(&v).unwrap(), expected);
    }

    #[test]
    fn error_top_level_must_be_object() {
        let v = json!([]);
        assert!(canonical(&v).is_err());
        let v = json!(5);
        assert!(canonical(&v).is_err());
        let v = json!("str");
        assert!(canonical(&v).is_err());
        let v = json!(true);
        assert!(canonical(&v).is_err());
        let v = json!(null);
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn error_float_rejected_even_nested() {
        assert!(canonical(&json!(3.14)).is_err());
        let v = json!({"arr": [1, 2.0, 3]});
        assert!(canonical(&v).is_err());
        let v = json!({"outer": {"inner": 2.5}});
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn adversarial_unicode_keys_and_deep_nesting() {
        use serde_json::Map;
        let mut map = Map::new();
        map.insert("😀".to_string(), json!(1));
        map.insert("a".to_string(), json!(2));
        let mut v = json!(map);
        for _ in 0..100 {
            v = json!({"level": v});
        }
        let res = canonical(&v);
        assert!(res.is_ok());
        let s = res.unwrap();
        assert!(s.contains("\"😀\":1"));
        assert!(!s.contains(' '));
        assert!(!s.contains('\n'));
        assert!(!s.contains('\r'));
        assert!(!s.contains('\t'));
    }
}
