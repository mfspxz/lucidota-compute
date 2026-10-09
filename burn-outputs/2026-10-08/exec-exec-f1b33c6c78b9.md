# Burn execution exec-f1b33c6c78b9

- ts: 2026-10-08T20:20:55Z
- lane: nvidia
- task_id: task-eaeabf4c91f2
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for head_hash in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: fcb42ced08be4dbf
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17724
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f1b33c6c78b9"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f1b33c6c78b9.txt

## Output excerpt

#[cfg(test)]
mod tests_head_hash {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn empty_entries_returns_genesis() {
        let entries: Vec<Map<String, Value>> = Vec::new();
        assert_eq!(head_hash(&entries), crate::store::GENESIS);
    }

    #[test]
    fn single_entry_with_hash_returns_that_hash() {
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::String("abc123".to_string()));
        let entries = vec![m];
        assert_eq!(head_hash(&entries), "abc123");
    }

    #[test]
    fn multiple_entries_uses_last_hash() {
        let mut first = Map::new();
        first.insert("hash".to_string(), Value::String("first".to_string()));
        let mut second = Map::new();
        second.insert("hash".to_string(), Value::String("second".to_string()));
        let entries = vec![first, second];
        assert_eq!(head_hash(&entries), "second");
    }

    #[test]
    fn non_string_hash_falls_back_to_genesis() {
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::Number(42.into()));
        let entries = vec![m];
        assert_eq!(head_hash(&entries), crate::store::GENESIS);
    }

    #[test]
    fn missing_hash_key_falls_back_to_genesis() {
        let mut m = Map::new();
        m.insert("other".to_string(), Value::String("value".to_string()));
        let entries = vec![m];
        assert_eq!(head_hash(&entries), crate::store::GENESIS);
    }

    #[test]
    fn adversarial_unicode_and_long_hash() {
        let mut m = Map::new();
        let long = "🦀".repeat(10_000);
        m.insert("hash".to_string(), Value::String(long.clone()));
        let entries = vec![m];
        assert_eq!(head_hash(&entries), long);
    }
}
