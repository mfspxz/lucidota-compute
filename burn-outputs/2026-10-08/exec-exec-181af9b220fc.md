# Burn execution exec-181af9b220fc

- ts: 2026-10-08T20:41:47Z
- lane: nvidia
- task_id: task-beeab5f50d95
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for bundle_hash in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ed567517c0e28d60
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20086
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-181af9b220fc"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-181af9b220fc.txt

## Output excerpt

#[cfg(test)]
mod tests_bundle_hash {
    use super::*;
    use serde_json::{json, Value};
    use sha2::{Digest, Sha256};

    #[test]
    fn test_empty_bundle() {
        let records: Vec<Value> = vec![];
        let hash = bundle_hash(&records).expect("empty bundle should succeed");
        let expected: String = Sha256::digest(b"[]")
            .iter()
            .map(|b| format!("{:02x}", b))
            .collect();
        assert_eq!(hash, expected);
    }

    #[test]
    fn test_single_object() {
        let obj = json!({"foo": 1});
        let records = vec![obj];
        let hash = bundle_hash(&records).expect("single object");
        let canon = crate::canon::canonical_any(&records[0]).expect("canonical");
        let joined = format!("[{}]", canon);
        let expected: String = Sha256::digest(joined.as_bytes())
            .iter()
            .map(|b| format!("{:02x}", b))
            .collect();
        assert_eq!(hash, expected);
    }

    #[test]
    fn test_multiple_objects_order_matters() {
        let a = json!({"a": 1});
        let b = json!({"b": 2});
        let records = vec![a.clone(), b.clone()];
        let hash = bundle_hash(&records).expect("multiple");
        let canon_a = crate::canon::canonical_any(&a).expect("canon a");
        let canon_b = crate::canon::canonical_any(&b).expect("canon b");
        let joined = format!("[{},{}]", canon_a, canon_b);
        let expected: String = Sha256::digest(joined.as_bytes())
            .iter()
            .map(|b| format!("{:02x}", b))
            .collect();
        assert_eq!(hash, expected);
        let records_rev = vec![b, a];
        let hash_rev = bundle_hash(&records_rev).expect("rev");
        let joined_rev = format!("[{},{}]", canon_b, canon_a);
        let expected_rev: String = Sha256::digest(joined_rev.as_bytes())
            .iter()
            .map(|b| format!("{:02x}", b))
            .collect();
        assert_eq!(hash_rev, expected_rev);
        assert_ne!(hash, hash_rev);
    }

    #[test]
    fn test_error_non_object() {
        let records = vec![json!("not an object")];
        let err = bundle_hash(&records).expect_err("should error on non-object");
        assert_eq!(err, "bundle: records must be objects");
    }

    #[test]
    fn test_error_mixed_types() {
        let records = vec![json!({"ok": true}), json!(42)];
        let err = bundle_hash(&records).expect_err("should error on mixed");
        assert_eq!(err, "bundle: records must be objects");
    }

    #[test]
    #[should_panic]
    fn test_adversarial_deep_nesting_stack_overflow() {
        fn nest(depth: usize) -> Value {
            if depth == 0 {
                json!({"leaf": true})
            } else {
                json!({"nest": nest(depth - 1)})
            }
        }
        let deep = nest(100_000);
        let records = vec![deep];
        let _ = bundle_hash(&records).expect("should not return Ok");
    }
}
