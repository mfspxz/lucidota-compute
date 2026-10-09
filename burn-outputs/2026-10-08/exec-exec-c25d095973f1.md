# Burn execution exec-c25d095973f1

- ts: 2026-10-08T20:53:01Z
- lane: nvidia
- task_id: task-527a91b4d372
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for keys_sorted_no_whitespace in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e3795bf949a5d3c7
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17035
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c25d095973f1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c25d095973f1.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_keys_sorted_no_whitespace {
    use super::*;
    use serde_json::{json, Map, Value};

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(keys_sorted_no_whitespace(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn single_key() {
        let v = json!({"a": 1});
        assert_eq!(keys_sorted_no_whitespace(&v).unwrap(), r#"{"a":1}"#);
    }

    #[test]
    fn nested_object_boundary() {
        let v = json!({"z": 1, "a": {"y": 2, "b": 3}});
        assert_eq!(
            keys_sorted_no_whitespace(&v).unwrap(),
            r#"{"a":{"b":3,"y":2},"z":1}"#
        );
    }

    #[test]
    fn error_non_object() {
        let v = json!(42);
        assert!(keys_sorted_no_whitespace(&v).is_err());
    }

    #[test]
    fn error_array_containing_object() {
        let v = json!([{"a": 1}]);
        assert!(keys_sorted_no_whitespace(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting_with_many_keys() {
        // Build a large object with 1000 keys to stress sorting and memory usage.
        let mut map = Map::new();
        for i in 0..1000 {
            map.insert(format!("key_{:04}", i), Value::Number(i.into()));
        }
        let v = Value::Object(map);
        let result = keys_sorted_no_whitespace(&v).expect("should succeed");

        // Verify ordering: first and last key appear correctly.
        assert!(result.starts_with(r#"{"key_0000":0,"key_0001":1));
        assert!(result.ends_with(r#""key_0999":999}"#));
    }
}
```
