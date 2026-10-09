# Burn execution exec-2dc826ba5383

- ts: 2026-10-08T20:47:06Z
- lane: nvidia
- task_id: task-0e748c2da7d9
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for keys_sorted_no_whitespace in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9db181288ae00188
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 50018
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2dc826ba5383"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2dc826ba5383.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_keys_sorted_no_whitespace {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object_is_canonical() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn single_key_preserved() {
        let v = json!({"answer": 42});
        assert_eq!(canonical(&v).unwrap(), r#"{"answer":42}"#);
    }

    #[test]
    fn nested_keys_sorted_recursively() {
        let v = json!({
            "z": 1,
            "a": {
                "y": 2,
                "b": 3
            },
            "m": {
                "n": null,
                "a": false
            }
        });
        assert_eq!(
            canonical(&v).unwrap(),
            r#"{"a":{"b":3,"y":2},"m":{"a":false,"n":null},"z":1}"#
        );
    }

    #[test]
    fn top_level_non_object_is_rejected() {
        let v = json!(false);
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn float_value_is_rejected() {
        let v = json!({"pi": 3.14});
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn adversarial_unicode_and_long_keys() {
        use serde_json::Map;
        let mut map = Map::new();
        map.insert("🚀".to_string(), json!(1));
        map.insert("å".to_string(), json!(2));
        map.insert("a".to_string(), json!(3));
        map.insert(
            "🔟🔟🔟🔟🔟🔟🔟🔟🔟🔟".to_string(),
            json!(4)
        );
        let v = json!(map);
        let canon = canonical(&v).expect("should succeed");
        assert!(canon.starts_with(r#"{"a":3"#));
        assert!(canon.ends_with(r#"}}"#));
        assert!(!canon.contains(|c: char| c.is_whitespace()));
    }
}
```
