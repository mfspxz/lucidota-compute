# Burn execution exec-c39d8c8b17e4

- ts: 2026-10-08T20:45:11Z
- lane: nvidia
- task_id: task-d4a82c4cf33b
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for bundle_hash in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 85581636a03989ac
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 28255
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c39d8c8b17e4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c39d8c8b17e4.txt

## Output excerpt

#[cfg(test)]
mod tests_bundle_hash {
    use super::*;
    use crate::{Value, Map};

    #[test]
    fn test_empty_bundle() {
        let records: Vec<Value> = Vec::new();
        let hash = bundle_hash(&records).expect("hash should succeed");
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_single_object_bundle() {
        let mut m = Map::new();
        m.insert("foo".to_string(), Value::Bool(true));
        let records = vec![Value::Object(m)];
        let hash = bundle_hash(&records).expect("hash should succeed");
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_two_objects_bundle() {
        let mut m1 = Map::new();
        m1.insert("a".to_string(), Value::Bool(true));
        m1.insert("b".to_string(), Value::Bool(false));
        let mut m2 = Map::new();
        m2.insert("b".to_string(), Value::Bool(false));
        m2.insert("a".to_string(), Value::Bool(true));
        let records = vec![Value::Object(m1), Value::Object(m2)];
        let hash = bundle_hash(&records).expect("hash should succeed");
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_err_non_object_string() {
        let records = vec![Value::String("not an object".to_string())];
        assert!(bundle_hash(&records).is_err());
    }

    #[test]
    fn test_err_null() {
        let records = vec![Value::Null];
        assert!(bundle_hash(&records).is_err());
    }

    #[test]
    fn test_adversarial_large_input() {
        let mut records = Vec::with_capacity(10_000);
        for i in 0..10_000 {
            let mut m = Map::new();
            m.insert("idx".to_string(), Value::Bool(i % 2 == 0));
            records.push(Value::Object(m));
        }
        let hash = bundle_hash(&records).expect("hash should succeed for large input");
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }
}
