# Burn execution exec-11e8f78867e7

- ts: 2026-10-08T20:11:29Z
- lane: nvidia
- task_id: task-c24b03fc1c2d
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for bundle_hash in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: cade3be3b9b10084
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16817
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-11e8f78867e7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-11e8f78867e7.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_bundle_hash {
    use super::*;
    use serde_json::{json, Map, Value, Number};

    /// Helper to compute the expected hash the same way `bundle_hash` does,
    /// but using the raw canonical strings so we don't duplicate the hashing logic.
    fn expected_hash(canonical_parts: &[String]) -> String {
        use sha2::{Digest, Sha256};
        let joined = format!("[{}]", canonical_parts.join(","));
        Sha256::digest(joined.as_bytes())
            .iter()
            .map(|b| format!("{:02x}", b))
            .collect()
    }

    #[test]
    fn bundle_hash_empty_records() {
        let records: &[Value] = &[];
        assert_eq!(bundle_hash(records).unwrap(), expected_hash(&[]));
    }

    #[test]
    fn bundle_hash_single_object() {
        let obj = json!({"a": 1, "b": "x"});
        let obj_val = Value::Object(obj.as_object().unwrap().clone());
        let canon = crate::canon::canonical_any(&obj_val).unwrap();
        let records = &[obj_val];
        assert_eq!(bundle_hash(records).unwrap(), expected_hash(&[canon]));
    }

    #[test]
    fn bundle_hash_two_objects() {
        let o1 = json!({"foo": true});
        let o2 = json!({"bar": 42});
        let v1 = Value::Object(o1.as_object().unwrap().clone());
        let v2 = Value::Object(o2.as_object().unwrap().clone());
        let c1 = crate::canon::canonical_any(&v1).unwrap();
        let c2 = crate::canon::canonical_any(&v2).unwrap();
        let records = &[v1, v2];
        assert_eq!(bundle_hash(records).unwrap(), expected_hash(&[c1, c2]));
    }

    #[test]
    fn bundle_hash_error_non_object() {
        let records = &[Value::String("not an object".to_string())];
        assert!(bundle_hash(records).is_err());
    }

    #[test]
    fn bundle_hash_error_mixed() {
        let records = &[
            Value::Object(Map::new()),
            Value::Number(Number::from(5)),
        ];
        assert!(bundle_hash(records).is_err());
    }

    #[test]
    fn bundle_hash_adversarial_long_key() {
        let long_key = "a".repeat(10_000);
        let obj = json!({long_key: "value"});
        let val = Value::Object(obj.as_object().unwrap().clone());
        let records = &[val];
        // Should not panic and return a valid 64‑character hex hash.
        let hash = bundle_hash(records).expect("bundle_hash succeeded");
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }
}
```
