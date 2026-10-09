# Burn execution exec-9d45ecd079e7

- ts: 2026-10-08T20:32:10Z
- lane: nvidia
- task_id: task-875182f12291
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for bundle_hash in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 887430bb30ed92e9
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24433
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9d45ecd079e7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9d45ecd079e7.txt

## Output excerpt

#[cfg(test)]
mod tests_bundle_hash {
    use super::*;
    use sha2::{Digest, Sha256};
    use serde_json::{json, Value};
    use super::canon::canonical_any;

    fn hash_of_string(s: &str) -> String {
        Sha256::digest(s.as_bytes())
            .iter()
            .map(|b| format!("{:02x}", b))
            .collect()
    }

    #[test]
    fn test_empty_records() {
        let records: Vec<Value> = vec![];
        let expected = hash_of_string("[]");
        assert_eq!(bundle_hash(&records).unwrap(), expected);
    }

    #[test]
    fn test_single_object() {
        let records = vec![json!({"a": 1})];
        let joined = format!("[{}]", canonical_any(&json!({"a": 1})).unwrap());
        let expected = hash_of_string(&joined);
        assert_eq!(bundle_hash(&records).unwrap(), expected);
    }

    #[test]
    fn test_two_objects_order_matters() {
        let r1 = json!({"a": 1});
        let r2 = json!({"b": 2});
        let records = vec![r1.clone(), r2.clone()];
        let joined = format!("[{},{}]",
            canonical_any(&r1).unwrap(),
            canonical_any(&r2).unwrap());
        let expected = hash_of_string(&joined);
        assert_eq!(bundle_hash(&records).unwrap(), expected);

        let records_rev = vec![r2, r1];
        let joined_rev = format!("[{},{}]",
            canonical_any(&r2).unwrap(),
            canonical_any(&r1).unwrap());
        let expected_rev = hash_of_string(&joined_rev);
        assert_eq!(bundle_hash(&records_rev).unwrap(), expected_rev);
        assert_ne!(bundle_hash(&records).unwrap(), bundle_hash(&records_rev).unwrap());
    }

    #[test]
    fn test_error_non_object() {
        let records = vec![json!("not an object")];
        assert!(bundle_hash(&records).is_err());
        let err = bundle_hash(&records).unwrap_err();
        assert_eq!(err, "bundle: records must be objects");
    }

    #[test]
    fn test_error_null() {
        let records = vec![json!(null)];
        assert!(bundle_hash(&records).is_err());
        let err = bundle_hash(&records).unwrap_err();
        assert_eq!(err, "bundle: records must be objects");
    }

    #[test]
    fn test_adversarial_large_key() {
        let big_key = "a".repeat(1_000_000);
        let record = json!({big_key: "value"});
        let records = vec![record];
        let res = bundle_hash(&records);
        assert!(res.is_ok());
        let hash = res.unwrap();
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }
}
