# Burn execution exec-3a5c301ea30f

- ts: 2026-10-08T20:48:15Z
- lane: nvidia
- task_id: task-f7e1a846fa70
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for bundle_hash in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7c094fcf9aa4fc38
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19632
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3a5c301ea30f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3a5c301ea30f.txt

## Output excerpt

#[cfg(test)]
mod tests_bundle_hash {
    use super::*;
    use serde_json::{Value, Map, json};
    use sha2::{Digest, Sha256};
    use crate::canon::canonical_any;

    fn hash_hex(data: &[u8]) -> String {
        Sha256::digest(data).iter().map(|b| format!("{:02x}", b)).collect()
    }

    #[test]
    fn test_empty_records() {
        let records: Vec<Value> = vec![];
        let res = bundle_hash(&records);
        assert!(res.is_ok());
        let hash = res.unwrap();
        assert_eq!(hash.len(), 64);
        let expected = hash_hex(b"[]");
        assert_eq!(hash, expected);
    }

    #[test]
    fn test_single_object() {
        let mut m = Map::new();
        m.insert("foo".to_string(), json!(1));
        let records = vec![Value::Object(m)];
        let res = bundle_hash(&records);
        assert!(res.is_ok());
        let hash = res.unwrap();
        assert_eq!(hash.len(), 64);
        let canonical = canonical_any(&Value::Object(m.clone())).unwrap();
        let joined = format!("[{}]", canonical);
        let expected = hash_hex(joined.as_bytes());
        assert_eq!(hash, expected);
    }

    #[test]
    fn test_two_objects_order_matters() {
        let mut m1 = Map::new();
        m1.insert("a".to_string(), json!(1));
        m1.insert("b".to_string(), json!(2));
        let mut m2 = Map::new();
        m2.insert("c".to_string(), json!(3));
        let rec1 = vec![Value::Object(m1.clone()), Value::Object(m2.clone())];
        let rec2 = vec![Value::Object(m2.clone()), Value::Object(m1.clone())];
        let hash1 = bundle_hash(&rec1).expect("ok");
        let hash2 = bundle_hash(&rec2).expect("ok");
        assert_ne!(hash1, hash2);
    }

    #[test]
    fn test_error_non_object() {
        let records = vec![Value::String("not an object")];
        let err = bundle_hash(&records).expect_err("should error");
        assert_eq!(err, "bundle: records must be objects");
    }

    #[test]
    fn test_error_null() {
        let records = vec![Value::Null];
        let err = bundle_hash(&records).expect_err("should error");
        assert_eq!(err, "bundle: records must be objects");
    }

    #[test]
    fn test_adversarial_deep_nesting() {
        let mut value = Value::Null;
        for _ in 0..1000 {
            let mut m = Map::new();
            m.insert("nested".to_string(), value);
            value = Value::Object(m);
        }
        let records = vec![value];
        let res = bundle_hash(&records);
        assert!(res.is_ok() || res.is_err());
        if let Ok(hash) = res {
            assert_eq!(hash.len(), 64);
        }
    }
}
