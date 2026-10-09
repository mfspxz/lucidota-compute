# Burn execution exec-31cae814382b

- ts: 2026-10-08T20:51:27Z
- lane: nvidia
- task_id: task-ea5afeba7011
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for bundle_hash in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 84a60eefe039e470
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18124
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-31cae814382b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-31cae814382b.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_bundle_hash {
    use super::bundle_hash;
    use serde_json::{Value, json};

    fn is_hex(s: &str) -> bool {
        s.chars().all(|c| c.is_ascii_hexdigit())
    }

    #[test]
    fn test_empty_records() {
        let records: Vec<Value> = vec![];
        let hash = bundle_hash(&records).expect("empty records should succeed");
        assert_eq!(hash.len(), 64);
        assert!(is_hex(&hash));
    }

    #[test]
    fn test_single_object_record() {
        let records = vec![json!({ "a": 1, "b": "x" })];
        let hash = bundle_hash(&records).expect("single object should succeed");
        assert_eq!(hash.len(), 64);
        assert!(is_hex(&hash));
    }

    #[test]
    fn test_multiple_object_records() {
        let records = vec![
            json!({ "z": 9, "a": 2 }),
            json!({ "m": true, "b": null }),
            json!({ "foo": [1, 2, 3] }),
        ];
        let hash = bundle_hash(&records).expect("multiple objects should succeed");
        assert_eq!(hash.len(), 64);
        assert!(is_hex(&hash));
    }

    #[test]
    fn test_error_non_object_element() {
        let records = vec![json!("not an object")];
        let err = bundle_hash(&records).expect_err("should reject non-object");
        assert_eq!(err, "bundle: records must be objects");
    }

    #[test]
    fn test_error_mixed_types() {
        let records = vec![json!({ "ok": true }), json!(42)];
        let err = bundle_hash(&records).expect_err("should reject mixed types");
        assert_eq!(err, "bundle: records must be objects");
    }

    #[test]
    fn test_adversarial_large_input() {
        // Build a large vector of simple objects; ensure no panic and correct output shape.
        let mut records = Vec::with_capacity(10_000);
        for i in 0..10_000 {
            records.push(json!({ "idx": i, "payload": vec![0; 8] }));
        }
        let hash = bundle_hash(&records).expect("large input should not panic");
        assert_eq!(hash.len(), 64);
        assert!(is_hex(&hash));
    }
}
```
