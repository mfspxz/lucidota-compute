# Burn execution exec-5c80d418bdf5

- ts: 2026-10-08T20:14:54Z
- lane: nvidia
- task_id: task-9961b5c1007b
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for canonical_value in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 09e351316aa43dc3
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16325
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5c80d418bdf5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5c80d418bdf5.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_canonical_value {
    use super::*;
    use serde_json::json;
    use std::panic;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical_value(&v).unwrap(), v);
    }

    #[test]
    fn nested_array_and_object() {
        let v = json!({
            "a": [{"c": 2, "b": 1}],
            "b": 0
        });
        let expected = json!({
            "a": [{"b": 1, "c": 2}],
            "b": 0
        });
        assert_eq!(canonical_value(&v).unwrap(), expected);
    }

    #[test]
    fn primitive_types() {
        let v = json!({
            "bool": true,
            "null": null,
            "int": -42,
            "uint": 99,
            "str": "hello"
        });
        assert_eq!(canonical_value(&v).unwrap(), v);
    }

    #[test]
    fn float_rejected() {
        assert!(canonical_value(&json!({"x": 1.5})).is_err());
    }

    #[test]
    fn nan_and_infinity_rejected() {
        let nan = serde_json::Number::from_f64(f64::NAN).unwrap();
        let inf = serde_json::Number::from_f64(f64::INFINITY).unwrap();
        let v_nan = json!({"x": nan});
        let v_inf = json!({"x": inf});
        assert!(canonical_value(&v_nan).is_err());
        assert!(canonical_value(&v_inf).is_err());
    }

    #[test]
    fn adversarial_deep_nesting_no_panic() {
        let mut v = json!({});
        let mut cur = &mut v;
        for _ in 0..1000 {
            if let Value::Object(map) = cur {
                map.insert("n".to_string(), json!({}));
                cur = map.get_mut("n").unwrap();
            } else {
                panic!("unexpected type while building deep nesting");
            }
        }
        let result = panic::catch_unwind(|| canonical_value(&v));
        assert!(result.is_ok());
        assert!(result.unwrap().is_ok());
    }
}
```
