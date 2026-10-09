# Burn execution exec-b2b3dd39fdc1

- ts: 2026-10-08T20:56:34Z
- lane: nvidia
- task_id: task-8a71281f9f3a
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for head_hash in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 410748cde2599580
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19110
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b2b3dd39fdc1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b2b3dd39fdc1.txt

## Output excerpt

Internal reasoning: Need to test head_hash: happy path with hash present, boundary empty, multiple entries; error path when hash missing or non-string; adversarial with huge vector or weird Unicode. Use serde_json::json to build Map<String,Value>. Import crate::store::GENESIS. Write six #[test] functions.

```rust
#[cfg(test)]
mod tests_head_hash {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn head_hash_returns_last_hash() {
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::String("abc123".to_string()));
        let entries = vec![m];
        assert_eq!(head_hash(&entries), "abc123");
    }

    #[test]
    fn head_hash_ignores_previous_entries() {
        let mut m1 = Map::new();
        m1.insert("hash".to_string(), Value::String("first".to_string()));
        let mut m2 = Map::new();
        m2.insert("hash".to_string(), Value::String("second".to_string()));
        let entries = vec![m1, m2];
        assert_eq!(head_hash(&entries), "second");
    }

    #[test]
    fn head_hash_empty_returns_genesis() {
        let entries: Vec<Map<String, Value>> = vec![];
        assert_eq!(head_hash(&entries), super::store::GENESIS);
    }

    #[test]
    fn head_hash_missing_hash_returns_genesis() {
        let mut m = Map::new();
        m.insert("other".to_string(), Value::String("value".to_string()));
        let entries = vec![m];
        assert_eq!(head_hash(&entries), super::store::GENESIS);
    }

    #[test]
    fn head_hash_non_string_hash_returns_genesis() {
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::Number(42.into()));
        let entries = vec![m];
        assert_eq!(head_hash(&entries), super::store::GENESIS);
    }

    #[test]
    fn head_hash_adversarial_large_vector() {
        let mut last = Map::new();
        last.insert("hash".to_string(), Value::String("target".to_string()));
        let mut entries = Vec::with_capacity(10_000);
        for i in 0..9_999 {
            let mut m = Map::new();
            m.insert("hash".to_string(), Value::String(format!("fill{}", i)));
            entries.push(m);
        }
        entries.push(last);
        assert_eq!(head_hash(&entries), "target");
    }
}
```
