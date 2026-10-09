# Burn execution exec-8e52081ab7a6

- ts: 2026-10-08T20:13:31Z
- lane: nvidia
- task_id: task-6f73e8c27631
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for head_hash in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a0b9f59c1fb2ddef
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 33868
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8e52081ab7a6"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8e52081ab7a6.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_head_hash {
    use super::head_hash;
    use crate::store::GENESIS;
    use serde_json::{Map, Value};

    fn make_entry(hash: impl Into<String>) -> Map<String, Value> {
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::String(hash.into()));
        m
    }

    #[test]
    fn test_single_entry_returns_hash() {
        let e = make_entry("abc123");
        let entries = vec![e];
        assert_eq!(head_hash(&entries), "abc123");
    }

    #[test]
    fn test_multiple_entries_returns_last_hash() {
        let e1 = make_entry("first");
        let e2 = make_entry("second");
        let e3 = make_entry("last_hash");
        let entries = vec![e1, e2, e3];
        assert_eq!(head_hash(&entries), "last_hash");
    }

    #[test]
    fn test_empty_entries_returns_genesis() {
        let entries: Vec<Map<String, Value>> = vec![];
        assert_eq!(head_hash(&entries), GENESIS);
    }

    #[test]
    fn test_last_entry_missing_hash_returns_genesis() {
        let mut m = Map::new();
        m.insert("other".to_string(), Value::String("value".into()));
        let entries = vec![m];
        assert_eq!(head_hash(&entries), GENESIS);
    }

    #[test]
    fn test_hash_non_string_returns_genesis() {
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::Number(42.into()));
        let entries = vec![m];
        assert_eq!(head_hash(&entries), GENESIS);
    }

    #[test]
    fn test_adversarial_large_vector_and_unicode_hash() {
        let mut entries = Vec::with_capacity(10_000);
        for i in 0..9_999 {
            let mut m = Map::new();
            m.insert("hash".to_string(), Value::String(format!("hash{}", i)));
            entries.push(m);
        }
        let mut last = Map::new();
        last.insert("hash".to_string(), Value::String("😀🚀☢️".to_string()));
        entries.push(last);
        assert_eq!(head_hash(&entries), "😀🚀☢️");
    }
}
```
