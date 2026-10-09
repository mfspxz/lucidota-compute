# Burn execution exec-409afdddcb46

- ts: 2026-10-08T21:09:26Z
- lane: nvidia
- task_id: task-fe85f6881191
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for canonical in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b9e9b0e10c0eed93
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22787
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-409afdddcb46"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-409afdddcb46.txt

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
    fn nested_object_sorted() {
        let v = json!({
            "c": {"z": 1, "a": 2},
            "a": {"x": 9},
            "b": []
        });
        assert_eq!(canonical(&v).unwrap(), r#"{"a":{"x":9},"b":[],"c":{"a":2,"z":1}}"#);
    }

    #[test]
    fn array_preserves_order_but_sorts_objects_inside() {
        let v = json!({
            "arr": [
                {"y": 2, "x": 1},
                {"b": 2, "a": 1}
            ]
        });
        assert_eq!(canonical(&v).unwrap(), r#"{"arr":[{"x":1,"y":2},{"a":1,"b":2}]}"#);
    }

    #[test]
    fn top_level_non_object_error() {
        assert!(canonical(&json!(42)).is_err());
        assert!(canonical(&json!("string")).is_err());
        assert!(canonical(&json!(true)).is_err());
    }

    #[test]
    fn float_number_error() {
        assert!(canonical(&json!({"x": 1.5})).is_err());
        assert!(canonical(&json!({"x": 0.0})).is_err());
    }

    #[test]
    fn adversarial_deep_nesting_does_not_panic() {
        let mut v = serde_json::Value::Object(serde_json::Map::new());
        let mut current = &mut v;
        for _ in 0..200 {
            let mut map = serde_json::Map::new();
            map.insert("next".to_string(), serde_json::Value::Object(serde_json::Map::new()));
            *current = serde_json::Value::Object(map);
            if let serde_json::Value::Object(ref mut m) = current {
                current = m.get_mut("next").unwrap();
            }
        }
        let res = canonical(&v);
        assert!(res.is_ok());
        let s = res.unwrap();
        assert!(!s.is_empty());
    }
}
