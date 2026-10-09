# Burn execution exec-3dab800e96d4

- ts: 2026-10-08T20:28:59Z
- lane: nvidia
- task_id: task-f83e7ba485b4
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for bundle_hash in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1ad5fd911af8816c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27083
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3dab800e96d4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3dab800e96d4.txt

## Output excerpt

Reasoning: Plan to test bundle_hash with empty input, single object, multiple objects (key-order invariance), error cases for non-objects, and an adversarial deep-nesting test to ensure no panic. Use std, crate, serde_json, and sha2 (already a dependency). Write six #[test] functions in a #[cfg(test)] mod tests_bundle_hash.

```rust
#[cfg(test)]
mod tests_bundle_hash {
    use super::*;
    use serde_json::{json, Map, Value};
    use sha2::{Digest, Sha256};

    #[test]
    fn test_empty_bundle_hash() {
        let records: Vec<Value> = vec![];
        let hash = bundle_hash(&records).expect("empty bundle");
        let mut hasher = Sha256::new();
        hasher.update(b"[]");
        let expected: String = hasher.finalize().iter().map(|b| format!("{:02x}", b)).collect();
        assert_eq!(hash, expected);
    }

    #[test]
    fn test_single_object_bundle_hash() {
        let mut m = Map::new();
        m.insert("foo".to_string(), json!(42));
        m.insert("bar".to_string(), json!(true));
        let records = vec![Value::Object(m)];
        let hash = bundle_hash(&records).expect("single object");
        let canonical = r#"[{"bar":true,"foo":42}]"#;
        let mut hasher = Sha256::new();
        hasher.update(canonical.as_bytes());
        let expected: String = hasher.finalize().iter().map(|b| format!("{:02x}", b)).collect();
        assert_eq!(hash, expected);
    }

    #[test]
    fn test_multiple_objects_key_order_insensitive() {
        let mut m1 = Map::new();
        m1.insert("z".to_string(), json!(1));
        m1.insert("a".to_string(), json!(2));
        let mut m2 = Map::new();
        m2.insert("m".to_string(), json!(3));
        m2.insert("
