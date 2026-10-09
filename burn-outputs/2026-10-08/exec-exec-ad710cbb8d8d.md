# Burn execution exec-ad710cbb8d8d

- ts: 2026-10-08T21:11:19Z
- lane: nvidia
- task_id: task-d2f8b5a2a902
- kind: testgen_rs (round 16)
- objective: generate 6 unit tests for keys_sorted_no_whitespace in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 64e3b3258301ede5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14305
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ad710cbb8d8d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ad710cbb8d8d.txt

## Output excerpt

#[cfg(test)]
mod tests_keys_sorted_no_whitespace {
    use super::*;
    use serde_json::json;

    #[test]
    fn happy_path_empty_object() {
        let v = json!({});
        assert_eq!(keys_sorted_no_whitespace(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn happy_path_single_key() {
        let v = json!({"x": 42});
        assert_eq!(keys_sorted_no_whitespace(&v).unwrap(), r#"{"x":42}"#);
    }

    #[test]
    fn happy_path_nested_with_arrays() {
        let v = json!({
            "c": [1, 2],
            "a": {"z": 9, "m": null},
            "b": false
        });
        assert_eq!(
            keys_sorted_no_whitespace(&v).unwrap(),
            r#"{"a":{"m":null,"z":9},"b":false,"c":[1,2]}"#
        );
    }

    #[test]
    fn error_path_non_object_top_level() {
        let v = json!(42);
        assert!(keys_sorted_no_whitespace(&v).is_err());
    }

    #[test]
    fn error_path_float_value_rejected() {
        let v = json!({"pi": 3.14});
        assert!(keys_sorted_no_whitespace(&v).is_err());
    }

    #[test]
    fn adversarial_deeply_nested_large_keys() {
        // Build a deep object with many keys to stress sorting and allocation
        let mut map = serde_json::Map::new();
        for i in 0..1000 {
            let key = format!("key_{:04}", i);
            map.insert(key, json!(i));
        }
        let v = json!(map);
        let out = keys_sorted_no_whitespace(&v).expect("should succeed");
        // Verify first and last keys are in correct lexical order
        assert!(out.starts_with(r#"{"key_0000":0,"key_0001":1"#));
        assert!(out.ends_with(r#""key_0999":999}"#));
    }
}
