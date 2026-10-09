# Burn execution exec-7edc8a6691f9

- ts: 2026-10-08T20:24:03Z
- lane: nvidia
- task_id: task-0216a0ff5e42
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for head_hash in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 600fcbf44e2cdcf5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12433
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-7edc8a6691f9"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7edc8a6691f9.txt

## Output excerpt

#[cfg(test)]
mod tests_head_hash {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn head_hash_returns_last_entry_hash() {
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::String("deadbeef".to_string()));
        let entries = vec![m];
        assert_eq!(head_hash(&entries), "deadbeef");
    }

    #[test]
    fn head_hash_uses_last_of_many() {
        let mut first = Map::new();
        first.insert("hash".to_string(), Value::String("first".to_string()));
        let mut second = Map::new();
        second.insert("hash".to_string(), Value::String("second".to_string()));
        let entries = vec![first, second];
        assert_eq!(head_hash(&entries), "second");
    }

    #[test]
    fn head_hash_returns_genesis_when_empty() {
        let entries: Vec<Map<String, Value>> = vec![];
        assert_eq!(head_hash(&entries), store::GENESIS);
    }

    #[test]
    fn head_hash_returns_genesis_when_missing_hash() {
        let mut m = Map::new();
        m.insert("other".to_string(), Value::String("value".to_string()));
        let entries = vec![m];
        assert_eq!(head_hash(&entries), store::GENESIS);
    }

    #[test]
    fn head_hash_returns_genesis_when_hash_not_string() {
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::Number(123.into()));
        let entries = vec![m];
        assert_eq!(head_hash(&entries), store::GENESIS);
    }

    #[test]
    fn head_hash_handles_adversarial_long_hash() {
        let big = "a".repeat(1_000_000);
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::String(big.clone()));
        let entries = vec![m];
        assert_eq!(head_hash(&entries), big);
    }
}
