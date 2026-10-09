# Burn execution exec-749cd63f65f4

- ts: 2026-10-08T20:22:35Z
- lane: nvidia
- task_id: task-bb33618fa93a
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for keys_sorted_no_whitespace in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6a6bb9cd915ee1e7
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14054
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-749cd63f65f4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-749cd63f65f4.txt

## Output excerpt

#[cfg(test)]
mod tests_keys_sorted_no_whitespace {
    use super::*;
    use serde_json::json;
    use serde_json::{Map, Value};

    #[test]
    fn test_simple_sort() {
        let v = json!({"z": 1, "a": 2});
        assert_eq!(canonical(&v).unwrap(), r#"{"a":2,"z":1}"#);
    }

    #[test]
    fn test_nested_sort() {
        let v = json!({"z": 1, "a": {"y": 2, "b": 3}});
        assert_eq!(canonical(&v).unwrap(), r#"{"a":{"b":3,"y":2},"z":1}"#);
    }

    #[test]
    fn test_object_with_array() {
        let v = json!({"b": [2, 1], "a": 3});
        assert_eq!(canonical(&v).unwrap(), r#"{"a":3,"b":[2,1]}"#);
    }

    #[test]
    fn test_top_level_array_error() {
        assert!(canonical(&json!([1, 2, 3])).is_err());
    }

    #[test]
    fn test_top_level_string_error() {
        assert!(canonical(&json!("hello")).is_err());
    }

    #[test]
    fn test_adversarial_deep_nesting() {
        // Build a depth‑20 nested object: {"a":{"a":{...}}}
        let mut v = Value::Object(Map::new());
        let mut cur = &mut v;
        for _ in 0..20 {
            let mut map = Map::new();
            map.insert("a".to_string(), Value::Object(Map::new()));
            *cur = Value::Object(map);
            if let Value::Object(ref mut inner) = cur {
                cur = inner.get_mut("a").unwrap();
            }
        }
        // Should succeed (no panic) and produce a sorted string.
        let _ = canonical(&v).expect("deep nesting should not error");
    }
}
