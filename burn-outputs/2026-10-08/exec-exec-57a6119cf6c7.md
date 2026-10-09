# Burn execution exec-57a6119cf6c7

- ts: 2026-10-08T20:36:57Z
- lane: nvidia
- task_id: task-0b55d0fed68c
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for head_hash in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ac0442ec4181b074
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12131
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-57a6119cf6c7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-57a6119cf6c7.txt

## Output excerpt

#[cfg(test)]
mod tests_head_hash {
    use super::*;
    use crate::store;
    use serde_json::{Map, Value};

    #[test]
    fn empty_slice_returns_genesis() {
        let entries: Vec<Map<String, Value>> = Vec::new();
        assert_eq!(head_hash(&entries), store::GENESIS);
    }

    #[test]
    fn single_entry_with_hash_returns_that_hash() {
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::String("abc123".to_string()));
        let entries = vec![m];
        assert_eq!(head_hash(&entries), "abc123");
    }

    #[test]
    fn multiple_entries_returns_last_hash() {
        let mut first = Map::new();
        first.insert("hash".to_string(), Value::String("first".to_string()));
        let mut last = Map::new();
        last.insert("hash".to_string(), Value::String("last".to_string()));
        let entries = vec![first, last];
        assert_eq!(head_hash(&entries), "last");
    }

    #[test]
    fn missing_hash_field_returns_genesis() {
        let mut m = Map::new();
        m.insert("other".to_string(), Value::String("value".to_string()));
        let entries = vec![m];
        assert_eq!(head_hash(&entries), store::GENESIS);
    }

    #[test]
    fn hash_non_string_returns_genesis() {
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::Number(42.into()));
        let entries = vec![m];
        assert_eq!(head_hash(&entries), store::GENESIS);
    }

    #[test]
    fn adversarial_empty_string_hash_returns_empty_string() {
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::String("".to_string()));
        let entries = vec![m];
        assert_eq!(head_hash(&entries), ""); // empty string, not GENESIS
    }
}
