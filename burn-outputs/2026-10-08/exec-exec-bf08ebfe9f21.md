# Burn execution exec-bf08ebfe9f21

- ts: 2026-10-08T20:38:32Z
- lane: nvidia
- task_id: task-8477cd009662
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for bundle_hash in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4e8a0c64e48bef78
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18059
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-bf08ebfe9f21"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-bf08ebfe9f21.txt

## Output excerpt

#[cfg(test)]
mod tests_bundle_hash {
    use super::*;
    use serde_json::{json, Value, Map};
    use sha2::{Digest, Sha256};

    #[test]
    fn test_empty_bundle() {
        let records: Vec<Value> = vec![];
        let hash = bundle_hash(&records).expect("empty bundle should succeed");
        let expected = format!("{:02x}", Sha256::digest(b"[]"));
        assert_eq!(hash, expected);
    }

    #[test]
    fn test_single_object() {
        let obj = json!({"a": 1, "b": "x"});
        let records = vec![obj.clone()];
        let hash = bundle_hash(&records).expect("single object");
        let canonical = crate::canon::canonical_any(&obj).expect("canonical");
        let joined = format!("[{}]", canonical);
        let expected = format!("{:02x}", Sha256::digest(joined.as_bytes()));
        assert_eq!(hash, expected);
    }

    #[test]
    fn test_multiple_objects_order_matters() {
        let o1 = json!({"a": 1});
        let o2 = json!({"b": 2});
        let records1 = vec![o1.clone(), o2.clone()];
        let records2 = vec![o2.clone(), o1.clone()];
        let hash1 = bundle_hash(&records1).expect("order1");
        let hash2 = bundle_hash(&records2).expect("order2");
        assert_ne!(hash1, hash2, "order should affect hash");
    }

    #[test]
    fn test_non_object_error() {
        let records = vec![json!("string"), json!(42)];
        let err = bundle_hash(&records).expect_err("should error on non-object");
        assert!(err.contains("bundle: records must be objects"));
    }

    #[test]
    fn test_null_error() {
        let records = vec![json!(null)];
        let err = bundle_hash(&records).expect_err("null should error");
        assert!(err.contains("bundle: records must be objects"));
    }

    #[test]
    fn test_adversarial_tampered_input_changes_hash() {
        let obj = json!({"a": 1, "b": 2});
        let mut records = vec![obj.clone(), obj.clone()];
        let hash = bundle_hash(&records).expect("baseline");
        // Insert a distinct object to change the hash
        records.push(json!({"c": 3}));
        let hash2 = bundle_hash(&records).expect("tampered");
        assert_ne!(hash, hash2, "adversarial modification should alter hash");
    }
}
