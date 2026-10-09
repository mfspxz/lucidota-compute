# Burn execution exec-9d9f9c5307dc

- ts: 2026-10-08T20:53:12Z
- lane: nvidia
- task_id: task-5ff6ba1d72b3
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for head_hash in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: bdeccc16c8758823
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16717
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9d9f9c5307dc"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9d9f9c5307dc.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_head_hash {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn empty_slice_returns_genesis() {
        let entries: [Map<String, Value>; 0] = [];
        assert_eq!(head_hash(&entries), crate::store::GENESIS);
    }

    #[test]
    fn single_entry_with_hash_returns_that_hash() {
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::String("abc123".to_string()));
        let entries = [m];
        assert_eq!(head_hash(&entries), "abc123".to_string());
    }

    #[test]
    fn multiple_entries_returns_last_hash() {
        let mut m1 = Map::new();
        m1.insert("hash".to_string(), Value::String("first".to_string()));
        let mut m2 = Map::new();
        m2.insert("hash".to_string(), Value::String("last".to_string()));
        let entries = [m1, m2];
        assert_eq!(head_hash(&entries), "last".to_string());
    }

    #[test]
    fn missing_hash_returns_genesis() {
        let mut m = Map::new();
        m.insert("other".to_string(), Value::String("value".to_string()));
        let entries = [m];
        assert_eq!(head_hash(&entries), crate::store::GENESIS);
    }

    #[test]
    fn non_string_hash_returns_genesis() {
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::Number(42.into()));
        let entries = [m];
        assert_eq!(head_hash(&entries), crate::store::GENESIS);
    }

    #[test]
    fn adversarial_malformed_hash_fallback() {
        // object
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::Object(Map::new()));
        assert_eq!(head_hash(&[m]), crate::store::GENESIS);
        // array
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::Array(vec![]));
        assert_eq!(head_hash(&[m]), crate::store::GENESIS);
        // boolean
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::Bool(true));
        assert_eq!(head_hash(&[m]), crate::store::GENESIS);
        // null
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::Null);
        assert_eq!(head_hash(&[m]), crate::store::GENESIS);
    }
}
```
