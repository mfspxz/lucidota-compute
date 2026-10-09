# Burn execution exec-42489be4d016

- ts: 2026-10-08T20:22:24Z
- lane: nvidia
- task_id: task-72b00fd47553
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for bundle_hash in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0c356083abf85f65
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18969
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-42489be4d016"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-42489be4d016.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_bundle_hash {
    use super::{bundle_hash, Value};
    use std::collections::HashMap;

    fn obj(map: HashMap<String, Value>) -> Value {
        Value::Object(map)
    }

    #[test]
    fn test_bundle_hash_empty_records() {
        let records: &[Value] = &[];
        let hash = bundle_hash(records).expect("hash should succeed");
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit() && c.is_ascii_lowercase()));
    }

    #[test]
    fn test_bundle_hash_single_object() {
        let mut m = HashMap::new();
        m.insert("foo".to_string(), Value::String("bar".to_string()));
        let records = &[obj(m)];
        let hash1 = bundle_hash(records).expect("hash should succeed");
        let hash2 = bundle_hash(records).expect("hash should succeed");
        assert_eq!(hash1, hash2);
        assert_eq!(hash1.len(), 64);
        assert!(hash1.chars().all(|c| c.is_ascii_hexdigit() && c.is_ascii_lowercase()));
    }

    #[test]
    fn test_bundle_hash_multiple_objects_order_matters() {
        let mut m1 = HashMap::new();
        m1.insert("a".to_string(), Value::Number(1));
        let mut m2 = HashMap::new();
        m2.insert("b".to_string(), Value::Number(2));
        let records_ab = &[obj(m1.clone()), obj(m2.clone())];
        let records_ba = &[obj(m2), obj(m1)];
        let hash_ab = bundle_hash(records_ab).expect("hash should succeed");
        let hash_ba = bundle_hash(records_ba).expect("hash should succeed");
        assert_ne!(hash_ab, hash_ba);
        assert_eq!(hash_ab.len(), 64);
        assert_eq!(hash_ba.len(), 64);
    }

    #[test]
    fn test_bundle_hash_error_non_object() {
        let records = &[Value::String("not an object".to_string())];
        let err = bundle_hash(records).expect_err("should reject non-object");
        assert_eq!(err, "bundle: records must be objects");
    }

    #[test]
    fn test_bundle_hash_error_mixed_types() {
        let mut m = HashMap::new();
        m.insert("ok".to_string(), Value::Bool(true));
        let records = &[obj(m), Value::Null];
        let err = bundle_hash(records).expect_err("should reject non-object");
        assert_eq!(err, "bundle: records must be objects");
    }

    #[test]
    fn test_bundle_hash_adversarial_large_input() {
        let mut m = HashMap::new();
        m.insert("x".to_string(), Value::String(std::iter::repeat('a').take(10_000).collect()));
        let records: Vec<Value> = std::iter::repeat_with(|| obj(m.clone()))
            .take(5_000)
            .collect();
        let hash = bundle_hash(&records).expect("hash should succeed even with large input");
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit() && c.is_ascii_lowercase()));
    }
}
```
