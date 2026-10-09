# Burn execution exec-c09261b0e395

- ts: 2026-10-08T20:43:16Z
- lane: nvidia
- task_id: task-2217cbd7ebed
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for canonical in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 477aa8c73f9919c4
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18850
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c09261b0e395"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c09261b0e395.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_canonical {
    use super::*;
    use serde_json::{Map, Value};
    use serde_json::json;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn nested_array_preserves_order() {
        let v = json!({"a": [2,1,3], "b": {"x":9, "y":8}});
        assert_eq!(canonical(&v).unwrap(), r#"{"a":[2,1,3],"b":{"x":9,"y":8}}"#);
    }

    #[test]
    fn deep_nesting_limit() {
        let mut v = Value::Object(Map::new());
        for _ in 0..100 {
            let mut m = Map::new();
            m.insert("k".to_string(), v);
            v = Value::Object(m);
        }
        let res = canonical(&v).expect("deep nesting should succeed");
        assert!(res.starts_with(r#"{"#.repeat(100)));
    }

    #[test]
    fn top_level_must_be_object() {
        assert!(canonical(&json!(42)).is_err());
        assert!(canonical(&json!("hello")).is_err());
    }

    #[test]
    fn nested_float_rejected() {
        let v = json!({"a": {"b": 3.14}});
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn adversarial_unicode_keys_and_strings() {
        let v = json!({
            "🟥": "value",
            "α": 1,
            "a": null
        });
        let canonical_str = canonical(&v).expect("should succeed");
        let alpha_pos = canonical_str.find('"α"').unwrap();
        let a_pos = canonical_str.find('"a"').unwrap();
        let red_pos = canonical_str.find('"🟥"').unwrap();
        assert!(alpha_pos < a_pos && a_pos < red_pos);
        assert!(canonical_str.contains(r#""🟥":"value""#));
    }
}
```
