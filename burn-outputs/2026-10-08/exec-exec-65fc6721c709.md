# Burn execution exec-65fc6721c709

- ts: 2026-10-08T20:22:59Z
- lane: nvidia
- task_id: task-47b52059420c
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for tail_hash in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c5b349b0ff79ad8d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17051
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-65fc6721c709"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-65fc6721c709.txt

## Output excerpt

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
    fn tail_hash_single_entry_with_hash() {
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::String("abc123".to_string()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), "abc123");
    }

    #[test]
    fn tail_hash_multiple_entries_returns_last() {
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
    fn tail_hash_missing_hash_returns_genesis() {
        let mut m = Map::new();
        m.insert("foo".to_string(), Value::String("bar".to_string()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn tail_hash_non_string_hash_returns_genesis() {
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::Number(42.into()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn tail_hash_adversarial_hostile_input() {
        // Hash containing null, newline, carriage return, and emoji
        let hash_str = "hash\u{0000}with\nnewline\r and \u{1F600}";
        let mut last = Map::new();
        last.insert("hash".to_string(), Value::String(hash_str.to_string()));
        let mut dummy = Map::new();
        dummy.insert("hash".to_string(), Value::String("dummy".to_string()));
        let entries = vec![dummy, last];
        assert_eq!(tail_hash(&entries), hash_str);
    }
}
