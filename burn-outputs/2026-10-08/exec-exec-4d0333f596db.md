# Burn execution exec-4d0333f596db

- ts: 2026-10-08T20:49:43Z
- lane: nvidia
- task_id: task-18a1352db49b
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for canonical in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9fa2d8c5a89dd935
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18089
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4d0333f596db"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4d0333f596db.txt

## Output excerpt

```rust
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
    fn nested_arrays_and_objects_preserve_array_order() {
        let v = json!({
            "c": [{"z": 1, "a": 2}, 3],
            "a": {"x": 9, "y": 8},
            "b": null
        });
        let expected = r#"{"a":{"x":9,"y":8},"b":null,"c":[{"a":2,"z":1},3]}"#;
        assert_eq!(canonical(&v).unwrap(), expected);
    }

    #[test]
    fn large_integers_and_negatives() {
        let v = json!({
            "max": 9_223_372_036_854_775_807i64,
            "min": -9_223_372_036_854_775_808i64,
            "zero": 0
        });
        let expected = r#"{"max":9223372036854775807,"min":-9223372036854775808,"zero":0}"#;
        assert_eq!(canonical(&v).unwrap(), expected);
    }

    #[test]
    fn top_level_must_be_object() {
        let v = json!([1, 2, 3]);
        assert!(canonical(&v).is_err());
        let v = json!("string");
        assert!(canonical(&v).is_err());
        let v = json!(42);
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn floats_are_rejected() {
        assert!(canonical(&json!({"x": 1.0})).is_err());
        assert!(canonical(&json!({"x": 3.14})).is_err());
        assert!(canonical(&json!({"x": -0.001})).is_err());
    }

    #[test]
    fn adversarial_deep_nesting_does_not_panic() {
        let mut v = json!({});
        let mut cur = &mut v;
        for _ in 0..100 {
            if let serde_json::Value::Object(map) = cur {
                map.insert("a".to_string(), json!({}));
                if let Some(serde_json::Value::Object(next)) = map.get_mut("a") {
                    cur = next;
                } else {
                    break;
                }
            } else {
                break;
            }
        }
        let res = canonical(&v);
        assert!(res.is_ok(), "canonical should not panic on deep nesting: {:?}", res.err());
        let s = res.unwrap();
        let open_braces = s.matches('{').count();
        assert_eq!(open_braces, 101);
    }
}
```
