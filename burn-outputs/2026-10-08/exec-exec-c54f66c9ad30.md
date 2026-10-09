# Burn execution exec-c54f66c9ad30

- ts: 2026-10-08T20:54:52Z
- lane: nvidia
- task_id: task-91037b851258
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for canonical in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8eefd7996488eea4
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18923
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c54f66c9ad30"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c54f66c9ad30.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical {
    use super::*;
    use serde_json::json;
    use serde_json::Map;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn nested_mixed() {
        let v = json!({
            "foo": [1, {"z": 2, "a": 3}],
            "bar": {"x": 0}
        });
        assert_eq!(canonical(&v).unwrap(),
            r#"{"bar":{"x":0},"foo":[1,{"a":3,"z":2}]}"#);
    }

    #[test]
    fn integer_numbers_preserved() {
        let v = json!({"a": 9223372036854775807, "b": -9223372036854775808});
        assert_eq!(canonical(&v).unwrap(),
            r#"{"a":9223372036854775807,"b":-9223372036854775808}"#);
    }

    #[test]
    fn top_level_non_object_err() {
        let v = json!(42);
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn float_inside_err() {
        let v = json!({"k": 3.14});
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting_does_not_panic() {
        let mut v = serde_json::Value::Object(Map::new());
        let mut cur = &mut v;
        for _ in 0..1000 {
            let mut map = Map::new();
            map.insert("next".to_string(), serde_json::Value::Object(Map::new()));
            *cur = serde_json::Value::Object(map);
            if let serde_json::Value::Object(ref mut m) = cur {
                cur = m.get_mut("next").unwrap();
            }
        }
        assert!(canonical(&v).is_ok());
    }
}
