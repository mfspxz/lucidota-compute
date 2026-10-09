# Burn execution exec-0bcb548ac305

- ts: 2026-10-08T20:55:13Z
- lane: nvidia
- task_id: task-76377acc0a61
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for tail_hash in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8f057b656cb6dc63
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12051
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0bcb548ac305"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0bcb548ac305.txt

## Output excerpt

Internal reasoning: plan six tests covering empty input, single hash, multiple entries, missing hash, non-string hash, and adversarial large/input with weird keys. Use only std and crate items.

```rust
#[cfg(test)]
mod tests_tail_hash {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn happy_empty_returns_genesis() {
        let entries: Vec<Map<String, Value>> = Vec::new();
        assert_eq!(tail_hash(&entries), crate::GENESIS);
    }

    #[test]
    fn happy_single_entry_with_hash() {
        let mut m = Map::new();
        m.insert("hash".into(), Value::String("abc123".into()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), "abc123");
    }

    #[test]
    fn happy_multiple_entries_uses_last() {
        let mut m1 = Map::new();
        m1.insert("hash".into(), Value::String("first".into()));
        let mut m2 = Map::new();
        m2.insert("hash".into(), Value::String("second".into()));
        let mut m3 = Map::new();
        m3.insert("hash".into(), Value::String("third".into()));
        let entries = vec![m1, m2, m3];
        assert_eq!(tail_hash(&entries), "third");
    }

    #[test]
    fn error_path_hash_not_string_falls_back() {
        let mut m = Map::new();
        m.insert("hash".into(), Value::Number(42.into()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), crate::GENESIS);
    }

    #[test]
    fn error_path_missing_hash_key_falls_back() {
        let mut m = Map::new();
        m.insert("foo".into(), Value::String("bar".into()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), crate::GENESIS);
    }

    #[test]
    fn adversarial_large_vector_with_unicode_and_extra_keys() {
        let mut entries = Vec::with_capacity(10_000);
        for i in 0..10_000 {
            let mut m = Map::new();
            m.insert("hash".into(), Value::String(format!("hash-{}-🚀", i)));
            m.insert("extra".into(), Value::String("x".repeat(100)));
            entries.push(m);
        }
        // last entry's hash should be returned
        assert_eq!(tail_hash(&entries), "hash-9999-🚀");
    }
}
```
