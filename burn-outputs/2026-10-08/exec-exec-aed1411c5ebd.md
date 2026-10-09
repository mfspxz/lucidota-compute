# Burn execution exec-aed1411c5ebd

- ts: 2026-10-08T20:49:57Z
- lane: nvidia
- task_id: task-696e332bd497
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for hash_stable in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b9bf04938bc40507
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24385
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-aed1411c5ebd"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-aed1411c5ebd.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_hash_stable {
    use super::hash_record;
    use serde_json::json;
    use serde_json::Map;

    #[test]
    fn test_hash_stable_empty_object() {
        let v = json!({});
        let h1 = hash_record(&v).expect("hashing empty object");
        let h2 = hash_record(&v).expect("hashing empty object");
        assert_eq!(h1, h2);
    }

    #[test]
    fn test_hash_stable_key_order_independence() {
        let v1 = json!({"z": 1, "a": 2});
        let v2 = json!({"a": 2, "z": 1});
        assert_eq!(
            hash_record(&v1).expect("hash v1"),
            hash_record(&v2).expect("hash v2")
        );
    }

    #[test]
    fn test_hash_stable_nested_arrays_and_objects() {
        let v = json!({
            "list": [{"x": 1}, {"y": 2}],
            "meta": {"count": 2}
        });
        let h1 = hash_record(&v).expect("hash nested");
        let h2 = hash_record(&v).expect("hash nested");
        assert_eq!(h1, h2);
    }

    #[test]
    fn test_hash_record_err_on_array() {
        let v = json!([1, 2, 3]);
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn test_hash_record_err_on_primitive() {
        let v = json!(42);
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn test_hash_stable_adversarial_deep_nesting() {
        // Build a deeply nested object (depth 1000) to test resistance to stack exhaustion.
        let mut v = json!({});
        let mut cur = &mut v;
        for _ in 0..1000 {
            if let serde_json::Value::Object(map) = cur {
                let new = Map::new();
                map.insert("next".to_string(), serde_json::Value::Object(new));
                cur = map.get_mut("next").unwrap();
            } else {
                panic!("unexpected type while building nested object");
            }
        }
        // Ensure hashing terminates and yields same result twice.
        let h1 = hash_record(&v).expect("hash deep nested");
        let h2 = hash_record(&v).expect("hash deep nested");
        assert_eq!(h1, h2);
    }
}
```
