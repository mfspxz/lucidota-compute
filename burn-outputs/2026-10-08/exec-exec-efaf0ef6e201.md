# Burn execution exec-efaf0ef6e201

- ts: 2026-10-08T20:35:44Z
- lane: nvidia
- task_id: task-8d77d150ac09
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for bundle_hash in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 74bab565aae8ec1c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 45203
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-efaf0ef6e201"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-efaf0ef6e201.txt

## Output excerpt

#[cfg(test)]
mod tests_bundle_hash {
    use super::*;
    use serde_json::{json, Value, Map};
    use sha2::{Digest, Sha256};
    use std::panic;

    #[test]
    fn test_bundle_hash_empty() {
        let records: Vec<Value> = vec![];
        let hash = bundle_hash(&records).expect("empty bundle");
        let mut hasher = Sha256::new();
        hasher.update(b"[]");
        let expected: String = hasher.finalize().iter().map(|b| format!("{:02x}", b)).collect();
        assert_eq!(hash, expected);
    }

    #[test]
    fn test_bundle_hash_single_object() {
        let obj = json!({"a": 1, "b": "x"});
        let records = vec![obj];
        let hash = bundle_hash(&records).expect("single object");
        let canonical = crate::canon::canonical_any(&json!({"a": 1, "b": "x"})).expect("canonical");
        let joined = format!("[{}]", canonical);
        let mut hasher = Sha256::new();
        hasher.update(joined.as_bytes());
        let expected: String = hasher.finalize().iter().map(|b| format!("{:02x}", b)).collect();
        assert_eq!(hash, expected);
    }

    #[test]
    fn test_bundle_hash_multiple_objects() {
        let o1 = json!({"z": 1, "a": 2});
        let o2 = json!({"b": [1, 2], "a": null});
        let records = vec![o1, o2];
        let hash = bundle_hash(&records).expect("multiple");
        let mut parts = Vec::new();
        for r in &records {
            parts.push(crate::canon::canonical_any(r).expect("canonical"));
        }
        let joined = format!("[{}]", parts.join(","));
        let mut hasher = Sha256::new();
        hasher.update(joined.as_bytes());
        let expected: String = hasher.finalize().iter().map(|b| format!("{:02x}", b)).collect();
        assert_eq!(hash, expected);
    }

    #[test]
    fn test_bundle_hash_error_non_object() {
        let records = vec![json!("not an object")];
        let err = bundle_hash(&records).expect_err("should error");
        assert_eq!(err, "bundle: records must be objects");
    }

    #[test]
    fn test_bundle_hash_error_mixed() {
        let records = vec![json!({"ok": true}), json!(42)];
        let err = bundle_hash(&records).expect_err("should error on second");
        assert_eq!(err, "bundle: records must be objects");
    }

    #[test]
    fn test_bundle_hash_adversarial_no_panic() {
        let mut deep = json!({});
        let mut cur = &mut deep;
        for _ in 0..1000 {
            *cur = json!({"nested": {}});
            if let Value::Object(map) = cur {
                cur = map.get_mut("nested").unwrap();
            } else {
                break;
            }
        }
        let records = vec![deep];
        let result = panic::catch_unwind(|| bundle_hash(&records));
        assert!(result.is_ok(), "bundle_hash panicked on adversarial input");
        let _ = result.unwrap();
    }
}
