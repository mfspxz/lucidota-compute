# Burn execution exec-706ad0578d79

- ts: 2026-10-08T20:32:20Z
- lane: nvidia
- task_id: task-63ef6352244b
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for canonical_value in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ff697d5ae01d4535
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22347
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-706ad0578d79"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-706ad0578d79.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_canonical_value {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn sorts_object_keys() {
        let v = json!({"c": 3, "a": 1, "b": 2});
        assert_eq!(canonical_value(&v).unwrap(), json!({"a": 1, "b": 2, "c": 3}));
    }

    #[test]
    fn sorts_nested_and_arrays_preserve_order() {
        let v = json!({
            "z": [{"y": 2, "a": 1}, {"b": 3}],
            "a": null,
            "m": {}
        });
        let expected = json!({
            "a": null,
            "m": {},
            "z": [
                {"a": 1, "y": 2},
                {"b": 3}
            ]
        });
        assert_eq!(canonical_value(&v).unwrap(), expected);
    }

    #[test]
    fn accepts_integers_bools_null() {
        let v = json!({
            "bool": true,
            "int": -42,
            "uint": 999999999999,
            "null": null
        });
        assert_eq!(canonical_value(&v).unwrap(), v);
    }

    #[test]
    fn rejects_floats() {
        assert!(canonical_value(&json!({"x": 0.0})).is_err());
        assert!(canonical_value(&json!({"x": 1.5})).is_err());
    }

    #[test]
    fn rejects_nested_floats() {
        let v = json!({"arr": [1, 2.0, 3]});
        assert!(canonical_value(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting_does_not_panic() {
        fn deep_object(depth: usize) -> Value {
            if depth == 0 {
                Value::Null
            } else {
                let mut m = Map::new();
                m.insert("depth".to_string(), Value::Number(serde_json::Number::from(depth as i64)));
                m.insert("next".to_string(), deep_object(depth - 1));
                Value::Object(m)
            }
        }
        let v = deep_object(200);
        assert!(canonical_value(&v).is_ok());
    }
}
```
