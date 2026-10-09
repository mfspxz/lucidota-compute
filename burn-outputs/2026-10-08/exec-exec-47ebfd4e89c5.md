# Burn execution exec-47ebfd4e89c5

- ts: 2026-10-08T20:36:58Z
- lane: nvidia
- task_id: task-4f9249d8cd48
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for hash_stable in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e2666efc6ac76834
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20253
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-47ebfd4e89c5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-47ebfd4e89c5.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_hash_stable {
    use super::hash_record;
    use serde_json::json;
    use std::panic;

    #[test]
    fn test_hash_stable_empty_object() {
        let v = json!({});
        let h1 = hash_record(&v).expect("hashing empty object");
        let h2 = hash_record(&v).expect("hashing empty object");
        assert_eq!(h1, h2);
    }

    #[test]
    fn test_hash_stable_order_independence() {
        let v1 = json!({"z": 9, "a": 1, "m": 5});
        let v2 = json!({"a": 1, "m": 5, "z": 9});
        let h1 = hash_record(&v1).expect("hashing first object");
        let h2 = hash_record(&v2).expect("hashing second object");
        assert_eq!(h1, h2);
    }

    #[test]
    fn test_hash_stable_nested_structure() {
        let v = json!({
            "outer": {
                "inner": [1, 2, {"x": "y"}],
                "flag": true
            },
            "seq": ["a", "b", "c"]
        });
        let h1 = hash_record(&v).expect("hashing nested object");
        let h2 = hash_record(&v).expect("hashing nested object again");
        assert_eq!(h1, h2);
    }

    #[test]
    fn test_hash_stable_err_non_object() {
        let v = json!(42); // primitive number
        assert!(hash_record(&v).is_err(), "hash_record should reject non‑object input");
    }

    #[test]
    fn test_hash_stable_err_array() {
        let v = json!(["a", "b"]); // JSON array
        assert!(hash_record(&v).is_err(), "hash_record should reject array input");
    }

    #[test]
    fn test_hash_stable_adversarial_deep_nesting() {
        // Build a deeply nested object (depth 10_000) – should not panic.
        let mut v = json!({});
        let mut cur = &mut v;
        for _ in 0..10_000 {
            if let serde_json::Value::Object(ref mut map) = cur {
                map.insert("next".to_string(), json!({}));
                cur = map.get_mut("next").unwrap();
            } else {
                panic!("unexpected type while nesting");
            }
        }
        // Ensure the function does not panic on hostile input.
        let result = panic::catch_unwind(|| hash_record(&v));
        assert!(result.is_ok(), "hash_record panicked on deep nesting");
        // If it returns Ok, the hash should be deterministic.
        if let Ok(h) = result.unwrap() {
            let h2 = hash_record(&v).expect("second hash");
            assert_eq!(h, h2, "hash not deterministic for deep input");
        }
    }
}
```
