# Burn execution exec-8c2c9d4abe96

- ts: 2026-10-08T20:48:49Z
- lane: nvidia
- task_id: task-6fb110035471
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for tail_hash in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9c498ed305972d63
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17013
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8c2c9d4abe96"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8c2c9d4abe96.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_tail_hash {
    use super::*;
    use serde_json::{json, Value, Map};

    #[test]
    fn tail_hash_empty_returns_genesis() {
        let entries: Vec<Map<String, Value>> = Vec::new();
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn tail_hash_single_entry_returns_its_hash() {
        let mut m = Map::new();
        m.insert("hash".into(), json!("abc123"));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), "abc123");
    }

    #[test]
    fn tail_hash_multiple_entries_returns_last_hash() {
        let mut first = Map::new();
        first.insert("hash".into(), json!("first"));
        let mut second = Map::new();
        second.insert("hash".into(), json!("second"));
        let mut third = Map::new();
        third.insert("hash".into(), json!("last"));
        let entries = vec![first, second, third];
        assert_eq!(tail_hash(&entries), "last");
    }

    #[test]
    fn tail_hash_missing_hash_fallback_to_genesis() {
        let mut m = Map::new();
        m.insert("other".into(), json!("value"));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn tail_hash_non_string_hash_fallback_to_genesis() {
        let mut m = Map::new();
        m.insert("hash".into(), json!(42)); // number, not a string
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn tail_hash_adversarial_large_and_weird_hash() {
        // Unicode-heavy hash, 10k characters
        let big: String = std::iter::repeat('あ').take(10_000).collect();
        let mut m = Map::new();
        m.insert("hash".into(), json!(big));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), big);
    }
}
```
