# Burn execution exec-8a8159459ba2

- ts: 2026-10-08T20:45:11Z
- lane: nvidia
- task_id: task-eb0db4b0a5d3
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for canonical in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: fbbc50c534412047
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18771
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8a8159459ba2"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8a8159459ba2.txt

## Output excerpt

Internal reasoning: outline test cases, ensure they fit constraints, count tokens roughly.

Now final output:

```rust
#[cfg(test)]
mod tests_canonical {
    use super::*;
    use serde_json::{json, Map};

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), "{}");
    }

    #[test]
    fn nested_sorting() {
        let v = json!({
            "c": {"z": 1, "a": 2},
            "a": {"x": 9},
            "b": []
        });
        let expected = r#"{"a":{"x":9},"b":[],"c":{"a":2,"z":1}}"#;
        assert_eq!(canonical(&v).unwrap(), expected);
    }

    #[test]
    fn array_order_preserved() {
        let v = json!({
            "arr": [10, 2, 5],
            "foo": "bar"
        });
        let expected = r#"{"arr":[10,2,5],"foo":"bar"}"#;
        assert_eq!(canonical(&v).unwrap(), expected);
    }

    #[test]
    fn top_level_must_be_object() {
        let v = json!([1, 2, 3]);
        assert!(canonical(&v).is_err());
        let v = json!("hello");
        assert!(canonical(&v).is_err());
        let v = json!(42);
        assert!(canonical(&v).is_err());
        let v = json!(true);
        assert!(canonical(&v).is_err());
        let v = json!(null);
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn floats_rejected() {
        assert!(canonical(&json!({"x": 1.5})).is_err());
        assert!(canonical(&json!({"y": -3.14})).is_err());
    }

    #[test]
    fn adversarial_large_and_unicode_keys() {
        let big_key = "a".repeat(10_000);
        let v = json!({big_key: 1});
        assert_eq!(canonical(&v).unwrap(), format!(r#"{{"{}:1"}}"#, big_key));

        let v = json!({
            "🟢": 0,
            "a": 1
        });
        let expected = r#"{"a":1,"🟢":0}"#;
        assert_eq!(canonical(&v).unwrap(), expected);

        let mut map = Map::new();
        for i in 0..1000 {
            map.insert(format!("key{:04}", i), serde_json::Value::Number(serde_json::Number::from(i)));
        }
        let v = serde_json::Value::Object(map);
        let res = canonical(&v).expect("should succeed");
        assert!(res.starts_with('{') && res.ends_with('}'));
    }
}
```
