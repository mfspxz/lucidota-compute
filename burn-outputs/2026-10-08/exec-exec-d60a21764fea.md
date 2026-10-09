# Burn execution exec-d60a21764fea

- ts: 2026-10-08T20:12:13Z
- lane: nvidia
- task_id: task-8b4147d1acec
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for tail_hash in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: bf1fafa844c1416f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23413
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d60a21764fea"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d60a21764fea.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_tail_hash {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn empty_entries_returns_genesis() {
        let entries: Vec<Map<String, Value>> = Vec::new();
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn single_entry_with_hash() {
        let mut m = Map::new();
        m.insert("hash".into(), Value::String("abc123".into()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), "abc123");
    }

    #[test]
    fn multiple_entries_last_wins() {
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
    fn last_entry_missing_hash_returns_genesis() {
        let mut first = Map::new();
        first.insert("hash".into(), Value::String("abc".into()));
        let mut second = Map::new(); // no hash field
        let entries = vec![first, second];
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn last_entry_hash_non_string_returns_genesis() {
        let mut first = Map::new();
        first.insert("hash".into(), Value::String("abc".into()));
        let mut second = Map::new();
        second.insert("hash".into(), Value::Number(42.into())); // not a string
        let entries = vec![first, second];
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn adversarial_large_and_unicode_hash() {
        let mut entries = Vec::with_capacity(10_000);
        for i in 0..9_999 {
            let mut m = Map::new();
            m.insert("hash".into(), Value::String(format!("hash{}", i)));
            entries.push(m);
        }
        let mut last = Map::new();
        // Unicode hash containing emojis and surrogate pairs
        last.insert("hash".into(), Value::String("🚀🌟💖".into()));
        entries.push(last);
        assert_eq!(tail_hash(&entries), "🚀🌟💖");
    }
}
```
