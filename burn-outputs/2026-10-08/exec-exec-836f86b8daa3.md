# Burn execution exec-836f86b8daa3

- ts: 2026-10-08T20:07:41Z
- lane: nvidia
- task_id: task-a5e678dd3768
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for tail_hash in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9469a5c4ee783f51
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 9522
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-836f86b8daa3"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-836f86b8daa3.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_tail_hash {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn tail_hash_empty_returns_genesis() {
        let entries: Vec<Map<String, Value>> = Vec::new();
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn tail_hash_single_entry_with_hash_returns_that_hash() {
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::String("abc123".to_string()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), "abc123");
    }

    #[test]
    fn tail_hash_multiple_entries_returns_last_hash() {
        let mut first = Map::new();
        first.insert("hash".to_string(), Value::String("first".to_string()));
        let mut second = Map::new();
        second.insert("hash".to_string(), Value::String("second".to_string()));
        let mut third = Map::new();
        third.insert("hash".to_string(), Value::String("third".to_string()));
        let entries = vec![first, second, third];
        assert_eq!(tail_hash(&entries), "third");
    }

    #[test]
    fn tail_hash_entry_with_non_string_hash_returns_genesis() {
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::Number(42.into()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn tail_hash_entry_missing_hash_field_returns_genesis() {
        let mut m = Map::new();
        m.insert("other".to_string(), Value::String("value".to_string()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn tail_hash_adversarial_malformed_input_returns_genesis() {
        // hash is null, hash is an object, and extra garbage entries
        let mut m1 = Map::new();
        m1.insert("hash".to_string(), Value::Null);
        let mut m2 = Map::new();
        m2.insert("hash".to_string(), Value::Object(Map::new()));
        let mut m3 = Map::new();
        m3.insert("hash".to_string(), Value::Array(vec![]));
        let entries
