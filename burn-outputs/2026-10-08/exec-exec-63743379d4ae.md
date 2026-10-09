# Burn execution exec-63743379d4ae

- ts: 2026-10-08T20:19:43Z
- lane: nvidia
- task_id: task-2d2af6edad67
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for tail_hash in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7e159bd7d9907ffc
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14307
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-63743379d4ae"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-63743379d4ae.txt

## Output excerpt

#[cfg(test)]
mod tests_tail_hash {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn empty_slice_returns_genesis() {
        let entries: Vec<Map<String, Value>> = vec![];
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn single_entry_with_hash_returns_that_hash() {
        let mut m = Map::new();
        m.insert("hash".into(), Value::String("abc123".into()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), "abc123");
    }

    #[test]
    fn multiple_entries_returns_last_hash() {
        let mut first = Map::new();
        first.insert("hash".into(), Value::String("first".into()));
        let mut second = Map::new();
        second.insert("hash".into(), Value::String("second".into()));
        let mut third = Map::new();
        third.insert("hash".into(), Value::String("third".into()));
        let entries = vec![first, second, third];
        assert_eq!(tail_hash(&entries), "third");
    }

    #[test]
    fn non_string_hash_falls_back_to_genesis() {
        let mut m = Map::new();
        m.insert("hash".into(), Value::Number(42.into()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn empty_string_hash_is_returned_as_is() {
        let mut m = Map::new();
        m.insert("hash".into(), Value::String("".into()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), "");
    }

    #[test]
    fn adversarial_large_and_unicode_input_does_not_panic() {
        let mut m = Map::new();
        // Unicode hash with emojis and non‑ASCII
        m.insert("hash".into(), Value::String("🚀✨🔐🧧🌐".into()));
        // Build a large vector (10_000 entries) where only the last has a hash
        let mut entries: Vec<Map<String, Value>> = Vec::with_capacity(10_000);
        for _ in 0..9_999 {
            entries.push(Map::new()); // no hash field
        }
        entries.push(m);
        // Should not panic and return the Unicode hash
        assert_eq!(tail_hash(&entries), "🚀✨🔐🧧🌐");
    }
}
