# Burn execution exec-e58b4ed42010

- ts: 2026-10-08T20:52:05Z
- lane: nvidia
- task_id: task-19c4ebcbdcad
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for tail_hash in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d9823f0eae71cfc0
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16771
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e58b4ed42010"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e58b4ed42010.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_tail_hash {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn tail_hash_returns_hash_of_last_entry() {
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::String("deadbeef".to_string()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), "deadbeef");
    }

    #[test]
    fn tail_hash_returns_genesis_when_empty() {
        let entries: Vec<Map<String, Value>> = Vec::new();
        assert_eq!(tail_hash(&entries), super::GENESIS);
    }

    #[test]
    fn tail_hash_returns_genesis_when_last_entry_missing_hash() {
        let mut m = Map::new();
        m.insert("foo".to_string(), Value::String("bar".to_string()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), super::GENESIS);
    }

    #[test]
    fn tail_hash_returns_genesis_when_hash_is_not_string() {
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::Number(123.into()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), super::GENESIS);
    }

    #[test]
    fn tail_hash_returns_genesis_when_hash_is_null() {
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::Null);
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), super::GENESIS);
    }

    #[test]
    fn tail_hash_adversarial_hostile_input() {
        // Build a large slice with varied malformed entries.
        let mut entries = Vec::with_capacity(500);
        for i in 0..499 {
            let mut m = Map::new();
            match i % 4 {
                0 => m.insert("hash".to_string(), Value::String(format!("ok{}", i))),
                1 => m.insert("hash".to_string(), Value::Bool(true)),
                2 => m.insert("hash".to_string(), Value::Array(vec![])),
                3 => {} // no hash field
            }
            entries.push(m);
        }
        // Final entry: hash contains unicode, control characters, and is very long.
        let mut last = Map::new();
        let tricky = "🚀\n\r\t💎✨".repeat(50);
        last.insert("hash".to_string(), Value::String(tricky.clone()));
        entries.push(last);
        assert_eq!(tail_hash(&entries), tricky);
    }
}
```
