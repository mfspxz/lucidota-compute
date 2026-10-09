# Burn execution exec-fcefa92b8bf0

- ts: 2026-10-08T20:27:21Z
- lane: nvidia
- task_id: task-50a3550c2952
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for head_hash in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 301391d1af9393a2
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17275
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fcefa92b8bf0"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fcefa92b8bf0.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_head_hash {
    use super::head_hash;
    use crate::store::GENESIS;
    use serde_json::{Value, Number};
    use std::collections::BTreeMap;

    /// Helper to create a map entry containing a `"hash"` field.
    fn entry(hash: &str) -> BTreeMap<String, Value> {
        let mut m = BTreeMap::new();
        m.insert("hash".to_string(), Value::String(hash.to_string()));
        m
    }

    #[test]
    /// Happy‑path: returns the hash from the last element.
    /// CI check: run `cargo test tests_head_hash::test_head_hash_last_entry`
    fn test_head_hash_last_entry() {
        let entries = vec![
            entry("first"),
            entry("second"),
            entry("last"),
        ];
        assert_eq!(head_hash(&entries), "last");
    }

    #[test]
    /// Boundary: empty slice falls back to GENESIS.
    /// CI check: run `cargo test tests_head_hash::test_head_hash_empty_returns_genesis`
    fn test_head_hash_empty_returns_genesis() {
        let entries: Vec<BTreeMap<String, Value>> = Vec::new();
        assert_eq!(head_hash(&entries), GENESIS);
    }

    #[test]
    /// Boundary: missing `"hash"` key falls back to GENESIS.
    /// CI check: run `cargo test tests_head_hash::test_head_hash_missing_hash_field`
    fn test_head_hash_missing_hash_field() {
        let mut m = BTreeMap::new();
        m.insert("other".to_string(), Value::String("value".to_string()));
        let entries = vec![m];
        assert_eq!(head_hash(&entries), GENESIS);
    }

    #[test]
    /// Error‑path: non‑string `"hash"` value falls back to GENESIS.
    /// CI check: run `cargo test tests_head_hash::test_head_hash_non_string_hash`
    fn test_head_hash_non_string_hash() {
        let mut m = BTreeMap::new();
        m.insert("hash".to_string(), Value::Number(Number::from(42)));
        let entries = vec![m];
        assert_eq!(head_hash(&entries), GENESIS);
    }

    #[test]
    /// Adversarial: large input does not panic and still reads the last element.
    /// CI check: run `cargo test tests_head_hash::test_head_hash_adversarial_large_vec`
    #[should_panic = false] // explicit documentation that no panic is expected
    fn test_head_hash_adversarial_large_vec() {
        let mut entries = Vec::with_capacity(10_000);
        for i in 0..10_000usize {
            let mut m = BTreeMap::new();
            m.insert("hash".to_string(), Value::String(format!("hash{i}")));
            entries.push(m);
        }
        if let Some(last) = entries.last_mut() {
            last.insert("hash".to_string(), Value::String("adversarial".to_string()));
        }
        assert_eq!(head_hash(&entries), "adversarial");
    }
}
```
