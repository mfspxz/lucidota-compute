# Burn execution exec-ec32d92248e1

- ts: 2026-10-08T20:23:51Z
- lane: nvidia
- task_id: task-f4fb17cf7e67
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for canonical in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5dd0f4696f8c4a3c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16685
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ec32d92248e1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ec32d92248e1.txt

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
    fn array_order_preserved() {
        let v = json!({"nums":[3,1,2],"letters":["c","a","b"]});
        let expected = r#"{"letters":["c","a","b"],"nums":[3,1,2]}"#;
        assert_eq!(canonical(&v).unwrap(), expected);
    }

    #[test]
    fn deep_nesting_sorted_each_level() {
        let v = json!({
            "z": {"b": 2, "a": 1},
            "a": {"y": 2, "x": {"d":4,"c":3}}
        });
        let expected = r#"{"a":{"x":{"c":3,"d":4},"y":2},"z":{"a":1,"b":2}}"#;
        assert_eq!(canonical(&v).unwrap(), expected);
    }

    #[test]
    fn top_level_must_be_object() {
        let v = json!(42);
        assert!(canonical(&v).is_err());
        let v = json!("hello");
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn float_rejected_anywhere() {
        let v = json!({"outer":{"inner":3.14}});
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn adversarial_long_keys_no_panic() {
        let long_key: String = std::iter::repeat('a').take(10_000).collect();
        let mut map = Map::new();
        map.insert(long_key.clone(), json!(0));
        map.insert("b".to_string(), json!(1));
        let v = serde_json::Value::Object(map);
        let canon = canonical(&v).expect("canonical should succeed");
        assert!(canon.contains(&long_key));
    }
}
