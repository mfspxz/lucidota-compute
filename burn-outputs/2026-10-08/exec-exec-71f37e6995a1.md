# Burn execution exec-71f37e6995a1

- ts: 2026-10-08T20:12:54Z
- lane: nvidia
- task_id: task-7c2618d27a3c
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for canonical_value in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3a07c98f3b813e53
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11159
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-71f37e6995a1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-71f37e6995a1.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_canonical_value {
    use super::*;
    use serde_json::json;

    #[test]
    fn sorts_object_keys() {
        let v = json!({"c": 1, "a": 2, "b": 3});
        assert_eq!(canonical_value(&v).unwrap(), json!({"a": 2, "b": 3, "c": 1}));
    }

    #[test]
    fn preserves_integer_numbers() {
        let v = json!({"x": 42, "y": -7});
        assert_eq!(canonical_value(&v).unwrap(), v);
    }

    #[test]
    fn handles_empty_containers() {
        let v = json!({"obj": {}, "arr": []});
        let expected = json!({"arr": [], "obj": {}});
        assert_eq!(canonical_value(&v).unwrap(), expected);
    }

    #[test]
    fn rejects_floats() {
        let v = json!({"num": 3.14});
        assert!(canonical_value(&v).is_err());
    }

    #[test]
    fn rejects_nan_and_infinity() {
        let v_nan = json!({"num": f64::NAN});
        let v_inf = json!({"num": f64::INFINITY});
        assert!(canonical_value(&v_nan).is_err());
        assert!(canonical_value(&v_inf).is_err());
    }

    #[test]
    fn adversarial_deep_nesting_does_not_panic() {
        // Build a deeply nested object (depth 1000) to test recursion limits.
        let mut v = json!({});
        let mut cur = &mut v;
        for _ in 0..1000 {
            if let Value::Object(map) = cur {
                map.insert("next".to_string(), json!({}));
                cur = map.get_mut("next").unwrap();
            } else {
                panic!("unexpected type while building nest");
            }
        }
        // The function should return Ok(Value) without panicking.
        let result = canonical_value(&v);
        assert!(result.is_ok());
    }
}
```
