# Burn execution exec-13684dadb7be

- ts: 2026-10-08T21:18:06Z
- lane: nvidia
- task_id: task-bce4a57a8cc9
- kind: testgen_rs (round 18)
- objective: generate 6 unit tests for keys_sorted_no_whitespace in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1d819a761a5850e1
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24792
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-13684dadb7be"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-13684dadb7be.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_keys_sorted_no_whitespace {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn single_key() {
        let v = json!({"a": 1});
        assert_eq!(canonical(&v).unwrap(), r#"{"a":1}"#);
    }

    #[test]
    fn nested_and_array_sorted() {
        let v = json!({"z":1,"a":{"y":2,"b":3},"c":[{"x":9,"a":0}]});
        assert_eq!(
            canonical(&v).unwrap(),
            r#"{"a":{"b":3,"y":2},"c":[{"a":0,"x":9}],"z":1}"#
        );
    }

    #[test]
    fn rejects_float_at_top_level() {
        assert!(canonical(&json!({"x":1.5})).is_err());
    }

    #[test]
    fn rejects_float_nested() {
        let v = json!({"outer":{"inner":3.14}});
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting_does_not_panic() {
        fn make_depth(d: usize) -> serde_json::Value {
            if d == 0 {
                json!({})
            } else {
                json!({"key": make_depth(d - 1)})
            }
        }
        let v = make_depth(1000);
        let out = canonical(&v).expect("canonical should handle deep nesting");
        assert!(out.starts_with(r#"{"key":{"#));
    }
}
```
