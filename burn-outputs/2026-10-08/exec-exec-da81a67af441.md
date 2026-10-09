# Burn execution exec-da81a67af441

- ts: 2026-10-08T20:27:16Z
- lane: nvidia
- task_id: task-5a35c0396f22
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for hash_stable in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d50208c365f65607
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19977
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-da81a67af441"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-da81a67af441.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_hash_stable {
    use super::hash_record;
    use serde_json::json;

    #[test]
    fn test_hash_stable_order_independence() {
        let v1 = json!({"b": 2, "a": 1});
        let v2 = json!({"a": 1, "b": 2});
        assert_eq!(hash_record(&v1).unwrap(), hash_record(&v2).unwrap());
    }

    #[test]
    fn test_hash_stable_same_input() {
        let v = json!({"x": null, "y": [1,2,3]});
        let h1 = hash_record(&v).unwrap();
        let h2 = hash_record(&v).unwrap();
        assert_eq!(h1, h2);
    }

    #[test]
    fn test_hash_stable_different_values() {
        let v1 = json!({"a": 1});
        let v2 = json!({"a": 2});
        assert_ne!(hash_record(&v1).unwrap(), hash_record(&v2).unwrap());
    }

    #[test]
    fn test_hash_stable_error_on_non_object() {
        let v = json!(42);
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn test_hash_stable_error_on_array() {
        let v = json!([1,2,3]);
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn test_hash_stable_adversarial_deep_nesting() {
        let mut v = json!({});
        let mut cur = &mut v;
        for _ in 0..1000 {
            if let serde_json::Value::Object(map) = cur {
                map.insert("next".to_string(), json!({}));
                if let Some(serde_json::Value::Object(next_map)) = map.get_mut("next") {
                    cur = next_map;
                } else {
                    break;
                }
            } else {
                break;
            }
        }
        let _ = hash_record(&v).expect("hashing deep nested object should succeed");
    }
}
```
