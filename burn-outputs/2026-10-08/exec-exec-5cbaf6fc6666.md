# Burn execution exec-5cbaf6fc6666

- ts: 2026-10-08T20:30:08Z
- lane: nvidia
- task_id: task-6b9c0c8817c7
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for keys_sorted_no_whitespace in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7298644621eaa833
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 79797
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5cbaf6fc6666"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5cbaf6fc6666.txt

## Output excerpt

#[cfg(test)]
mod tests_keys_sorted_no_whitespace {
    use super::*;
    use serde_json::json;

    #[test]
    fn test_simple_object() {
        let v = json!({"z": 1, "a": 2});
        assert_eq!(
            keys_sorted_no_whitespace(&v).unwrap(),
            r#"{"a":2,"z":1}"#
        );
    }

    #[test]
    fn test_nested_object() {
        let v = json!({"z":1,"a":{"y":2,"b":3}});
        assert_eq!(
            keys_sorted_no_whitespace(&v).unwrap(),
            r#"{"a":{"b":3,"y":2},"z":1}"#
        );
    }

    #[test]
    fn test_object_with_array() {
        let v = json!({"b":[{"y":2,"a":1}],"c":3,"a":{}});
        assert_eq!(
            keys_sorted_no_whitespace(&v).unwrap(),
            r#"{"a":{},"b":[{"a":1,"y":2}],"c":3}"#
        );
    }

    #[test]
    fn test_error_number() {
        let v = json!(42);
        assert!(keys_sorted_no_whitespace(&v).is_err());
    }

    #[test]
    fn test_error_string() {
        let v = json!("hello");
        assert!(keys_sorted_no_whitespace(&v).is_err());
    }

    #[test]
    fn test_adversarial_large_object() {
        let mut map = serde_json::Map::new();
        for i in 0..10_000 {
            map.insert(format!("key_{:05}", i), serde_json::json!(i));
        }
        let v = serde_json::Value::Object(map);
        let result = keys_sorted_no_whitespace(&v).expect("should succeed");
        assert!(result.starts_with(r#"{"key_00000":0,"#));
        assert!(!result.contains(' '));
        assert!(!result.contains('\n'));
        assert!(!result.contains('\r'));
        assert!(!result.contains('\t'));
    }
}
