# Burn execution exec-f71ba7113a4d

- ts: 2026-10-08T21:08:12Z
- lane: nvidia
- task_id: task-6cf3569cad08
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for canonical_value in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0345a21a4a6b2069
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24931
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f71ba7113a4d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f71ba7113a4d.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_canonical_value {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical_value(&v).unwrap(), json!({}));
    }

    #[test]
    fn nested_array_order_preserved() {
        let v = json!({"arr": [{"z": 1, "a": 2}, [3, {"b": 2, "a": 1}]]});
        let expected = json!({"arr": [{"a": 2, "z": 1}, [3, {"a": 1, "b": 2}]]});
        assert_eq!(canonical_value(&v).unwrap(), expected);
    }

    #[test]
    fn mixed_types_unchanged() {
        let v = json!({
            "bool": true,
            "null": null,
            "int": -42,
            "uint": 999_999_999_999,
            "str": "hello"
        });
        assert_eq!(canonical_value(&v).unwrap(), v);
    }

    #[test]
    fn float_rejected() {
        assert!(canonical_value(&json!({"x": 1.5})).is_err());
        assert!(canonical_value(&json!({"y": 2.0})).is_err());
    }

    #[test]
    fn integer_like_float_rejected() {
        assert!(canonical_value(&json!({"num": 3.0})).is_err());
    }

    #[test]
    fn adversarial_deep_nesting_does_not_panic() {
        let mut v = json!({});
        for _ in 0..1000 {
            v = json!({"level": v});
        }
        assert!(canonical_value(&v).is_ok());
    }
}
```
