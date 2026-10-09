# Burn execution exec-c32b0d03fdaa

- ts: 2026-10-08T20:32:42Z
- lane: nvidia
- task_id: task-246782706199
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for tail_hash in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d2a8f33a28034a5f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19686
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c32b0d03fdaa"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c32b0d03fdaa.txt

## Output excerpt

#[cfg(test)]
mod tests_tail_hash {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn tail_hash_empty_returns_genesis() {
        let slice: &[Map<String, Value>] = &[];
        assert_eq!(tail_hash(slice), GENESIS);
    }

    #[test]
    fn tail_hash_single_entry_with_string_hash() {
        let mut m = Map::new();
        m.insert("hash".into(), Value::String("abc123".into()));
        let slice = &[m];
        assert_eq!(tail_hash(slice), "abc123");
    }

    #[test]
    fn tail_hash_multiple_entries_returns_last() {
        let mut first = Map::new();
        first.insert("hash".into(), Value::String("first".into()));
        let mut second = Map::new();
        second.insert("hash".into(), Value::String("second".into()));
        let mut third = Map::new();
        third.insert("hash".into(), Value::String("third".into()));
        let slice = &[first, second, third];
        assert_eq!(tail_hash(slice), "third");
    }

    #[test]
    fn tail_hash_missing_hash_returns_genesis() {
        let mut m = Map::new();
        m.insert("foo".into(), Value::String("bar".into()));
        let slice = &[m];
        assert_eq!(tail_hash(slice), GENESIS);
    }

    #[test]
    fn tail_hash_non_string_hash_returns_genesis() {
        let mut m = Map::new();
        m.insert("hash".into(), Value::Number(42.into()));
        let slice = &[m];
        assert_eq!(tail_hash(slice), GENESIS);
    }

    #[test]
    fn tail_hash_adversarial_hostile_caller() {
        // Hostile caller supplies an entry with an extremely large Unicode hash.
        let mut m = Map::new();
        let big_hash = "🦀".repeat(10_000);
        m.insert("hash".into(), Value::String(big_hash.clone().into()));
        let slice = &[m];
        assert_eq!(tail_hash(slice), big_hash);
    }
}
