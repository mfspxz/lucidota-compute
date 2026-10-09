# Burn execution exec-3b0e8a94bea8

- ts: 2026-10-08T20:22:32Z
- lane: nvidia
- task_id: task-c7d284b712ac
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for canonical in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5c9a1ef13dbaf9ff
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17450
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3b0e8a94bea8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3b0e8a94bea8.txt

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
    fn nested_sorted_keys() {
        let v = json!({"c": {}, "a": {"z":1, "m":2}, "b": []});
        assert_eq!(canonical(&v).unwrap(), r#"{"a":{"m":2,"z":1},"b":[],"c":{}}"#);
    }

    #[test]
    fn canonical_any_array() {
        let v = json!([{"z":1,"a":2}, {"b":3}]);
        let expected = r#"[{"a":2,"z":1},{"b":3}]"#;
        assert_eq!(canonical_any(&v).unwrap(), expected);
    }

    #[test]
    fn top_level_not_object_error() {
        let v = json!([]);
        assert!(canonical(&v).is_err());
        let v = json!(5);
        assert!(canonical(&v).is_err());
        let v = json!("str");
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn float_number_error() {
        let v = json!({"x":1.5});
        assert!(canonical(&v).is_err());
        let v = json!(3.14);
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn adversarial_null_byte_key() {
        use serde_json::Value;
        let mut map = serde_json::Map::new();
        let key = vec![0u8; 5].into_iter().map(|b| b as char).collect::<String>();
        map.insert(key.clone(), json!(42));
        let v = Value::Object(map);
        let res = canonical(&v);
        assert!(res.is_ok());
        let canon = res.unwrap();
        let parsed: Value = serde_json::from_str(&canon).expect("canonical output must be valid JSON");
        if let Value::Object(obj) = parsed {
            assert!(obj.contains_key(&key));
            assert_eq!(obj.get(&key).unwrap(), &json!(42));
        } else {
            panic!("canonical did not return an object");
        }
    }
}
