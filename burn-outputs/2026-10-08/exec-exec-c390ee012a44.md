# Burn execution exec-c390ee012a44

- ts: 2026-10-08T20:14:49Z
- lane: nvidia
- task_id: task-310b3ecb3406
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for bundle_hash in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4be5bf6490d38768
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24135
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c390ee012a44"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c390ee012a44.txt

## Output excerpt

#[cfg(test)]
mod tests_bundle_hash {
    use super::*;
    use serde_json::{Value, json, Map};
    use sha2::{Digest, Sha256};

    /// Helper that computes the expected hash using the same logic as `bundle_hash`
    /// but calls `canonical_any` directly so we can verify the function's output.
    fn expected_hash(records: &[Value]) -> String {
        let mut parts = Vec::new()
            .with_capacity(records.len());
        for r in records {
            let canon = crate::canon::canonical_any(r)
                .expect("canonicalization should succeed for valid JSON objects");
            parts.push(canon);
        }
        let joined = format!("[{}]", parts.join(","));
        Sha256::digest(joined.as_bytes())
            .iter()
            .map(|b| format!("{:02x}", b))
            .collect()
    }

    #[test]
    fn test_bundle_hash_empty() {
        let records: Vec<Value> = vec![];
        let expected = expected_hash(&records);
        assert_eq!(bundle_hash(&records).unwrap(), expected);
    }

    #[test]
    fn test_bundle_hash_single_object() {
        let records = vec![json!({"a": 1, "b": "x"})];
        let expected = expected_hash(&records);
        assert_eq!(bundle_hash(&records).unwrap(), expected);
    }

    #[test]
    fn test_bundle_hash_multiple_objects_order_matters() {
        let records = vec![
            json!({"z": 1, "a": 2}),
            json!({"b": [1, 2], "c": null}),
        ];
        let expected = expected_hash(&records);
        assert_eq!(bundle_hash(&records).unwrap(), expected);
    }

    #[test]
    fn test_bundle_hash_err_non_object() {
        let records = vec![json!("I am a string")];
        let err = bundle_hash(&records).expect_err("Expected error for non‑object");
        assert!(err.contains("records must be objects"));
    }

    #[test]
    fn test_bundle_hash_err_mixed_objects_and_primitive() {
        let records = vec![json!({"ok": true}), json!(42)];
        let err = bundle_hash(&records).expect_err("Expected error for mixed types");
        assert!(err.contains("records must be objects"));
    }

    #[test]
    fn test_bundle_hash_adversarial_large_and_nested_object() {
        // Build a large object with many keys and a nested structure.
        let mut outer = Map::new();
        for i in 0..1_000 {
            outer.insert(format!("key_{}", i), json!(i));
        }
        let mut inner = Map::new();
        inner.insert("deep".to_string(), json!(vec![0; 100]));
        outer.insert("nested", json!(inner));
        let records = vec![json!(outer)];

        // The function should not panic and should return a valid 64‑char hex hash.
        let hash = bundle_hash(&records).expect("Hashing large object should succeed");
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii
