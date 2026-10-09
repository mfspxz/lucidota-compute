# Burn execution exec-0996dedbb9f5

- ts: 2026-10-08T21:02:58Z
- lane: nvidia
- task_id: task-2192686e7f61
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for hash_record in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 007d10894bfe7869
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21918
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0996dedbb9f5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0996dedbb9f5.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_hash_record {
    use super::*;
    use serde_json::json;

    #[test]
    fn hash_empty_object() {
        let v = json!({});
        assert_eq!(
            hash_record(&v).unwrap(),
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        );
    }

    #[test]
    fn hash_nested_structure() {
        let v = json!({"a": [1, {"b": 2}, null], "c": false});
        let h1 = hash_record(&v).unwrap();
        let h2 = hash_record(&v).unwrap();
        assert_eq!(h1, h2);
        assert_eq!(h1.len(), 64);
        let v2 = json!({"c": false, "a": [1, {"b": 2}, null]});
        assert_eq!(hash_record(&v2).unwrap(), h1);
    }

    #[test]
    fn hash_large_integer() {
        let v = json!({"big": 12345678901234567890i64});
        let h = hash_record(&v).unwrap();
        assert_eq!(h.len(), 64);
    }

    #[test]
    fn hash_rejects_float() {
        let v = json!({"x": 1.5});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_rejects_non_integer_number() {
        let v = json!({"y": 3.14});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    #[should_panic]
    fn adversarial_deep_nesting() {
        let mut v = serde_json::Value::Null;
        for _ in 0..10_000 {
            v = serde_json::json!([v]);
        }
        let _ = hash_record(&v);
    }
}
```
