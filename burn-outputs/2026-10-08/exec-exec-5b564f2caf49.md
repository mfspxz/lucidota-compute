# Burn execution exec-5b564f2caf49

- ts: 2026-10-08T20:58:19Z
- lane: nvidia
- task_id: task-42a8ba861bd4
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for keys_sorted_no_whitespace in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 046961b6f4a389f3
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21704
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5b564f2caf49"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5b564f2caf49.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_keys_sorted_no_whitespace {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(keys_sorted_no_whitespace(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn single_key() {
        let v = json!({"x": 42});
        assert_eq!(keys_sorted_no_whitespace(&v).unwrap(), r#"{"x":42}"#);
    }

    #[test]
    fn nested_sorting() {
        let v = json!({"c": {"z": 1, "a": 2}, "b": 3, "a": 0});
        assert_eq!(
            keys_sorted_no_whitespace(&v).unwrap(),
            r#"{"a":0,"b":3,"c":{"a":2,"z":1}}"#
        );
    }

    #[test]
    fn error_non_object() {
        let v = json!(42);
        assert!(keys_sorted_no_whitespace(&v).is_err());
    }

    #[test]
    fn error_array_contains_object() {
        let v = json!([{"a": 1}]);
        assert!(keys_sorted_no_whitespace(&v).is_err());
    }

    #[test]
    fn adversarial_deeply_nested_malformed() {
        let mut map = serde_json::Map::new();
        for i in 0..1000 {
            map.insert(format!("key{:04}", i), json!(i));
        }
        let v = json!(map);
        let res = keys_sorted_no_whitespace(&v).expect("should succeed");
        assert!(res.starts_with(r#"{"key0000":0,"key0001
