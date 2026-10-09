# Burn execution exec-d38cca75b527

- ts: 2026-10-08T20:46:25Z
- lane: nvidia
- task_id: task-f8617ba39078
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for canonical in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 90b25f933bd5e43e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14025
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d38cca75b527"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d38cca75b527.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_canonical {
    use super::*;
    use serde_json::json;
    use serde_json::map::Map;
    use serde_json::Value;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn nested_sort_and_array_preserve() {
        let v = json!({
            "c": [10, 2, 5],
            "a": {"z": 1, "m": {"x": 9, "a": 0}},
            "b": true
        });
        let expected = r#"{"a":{"m":{"a":0,"x":9},"z":1},"b":true,"c":[10,2,5]}"#;
        assert_eq!(canonical(&v).unwrap(), expected);
    }

    #[test]
    fn many_keys_sorted() {
        let mut map = Map::new();
        for i in (0..5).rev() {
            map.insert(format!("k{}", i), Value::Number(serde_json::Number::from(i)));
        }
        let v = Value::Object(map);
        let expected = r#"{"k0":0,"k1":1,"k2":2,"k3":3,"k4":4}"#;
        assert_eq!(canonical(&v).unwrap(), expected);
    }

    #[test]
    fn top_level_not_object() {
        let v = json!([1, 2, 3]);
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn float_rejected() {
        assert!(canonical(&json!({"x": 1.5})).is_err());
        assert!(canonical(&json!({"y": -0.25})).is_err());
    }

    #[test]
    fn adversarial_unicode_and_control_keys() {
        let v = json!({
            "😀": "smile",
            "key\nwith\nnewline": 42,
            "key\u0000null": null
        });
        let canon = canonical(&v).expect("canonical should succeed");
        let _hash = hash_record(&v).expect("hash should succeed");
        assert_eq!(hash_record(&v).unwrap(), hash_record(&v).unwrap());
    }
}
```
