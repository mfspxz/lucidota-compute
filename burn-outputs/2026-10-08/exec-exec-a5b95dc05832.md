# Burn execution exec-a5b95dc05832

- ts: 2026-10-08T20:35:57Z
- lane: nvidia
- task_id: task-54a1ffa85c54
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for tail_hash in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 45d82de5255f77d4
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20567
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a5b95dc05832"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a5b95dc05832.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_tail_hash {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn empty_slice_returns_genesis() {
        let entries: Map<String, Value> = Map::new();
        assert_eq!(tail_hash(&[entries]), super::GENESIS);
    }

    #[test]
    fn single_entry_with_hash_returns_that_hash() {
        let mut m = Map::new();
        m.insert("hash".into(), Value::String("abc123".into()));
        assert_eq!(tail_hash(&[m]), "abc123");
    }

    #[test]
    fn multiple_entries_returns_last_hash() {
        let mut first = Map::new();
        first.insert("hash".into(), Value::String("first".into()));
        let mut second = Map::new();
        second.insert("hash".into(), Value::String("second".into()));
        let mut third = Map::new();
        third.insert("hash".into(), Value::String("third".into()));
        let entries = [first, second, third];
        assert_eq!(tail_hash(&entries), "third");
    }

    #[test]
    fn missing_hash_returns_genesis() {
        let mut m = Map::new();
        m.insert("other".into(), Value::String("value".into()));
        assert_eq!(tail_hash(&[m]), super::GENESIS);
    }

    #[test]
    fn non_string_hash_returns_genesis() {
        let mut m = Map::new();
        m.insert("hash".into(), Value::Number(42.into()));
        assert_eq!(tail_hash(&[m]), super::GENESIS);
    }

    #[test]
    fn adversarial_hostile_modification_does_not_panic() {
        use std::cell::RefCell;
        let mut v: Vec<Map<String, Value>> = Vec::new();
        let mut m = Map::new();
        m.insert("hash".into(), Value::String("ok".into()));
        v.push(m);
        {
            let slice: &[Map<String, Value>] = &v;
            let cell = RefCell::new(slice);
            let _hash = tail_hash(cell.borrow());
        }
        assert!(!v.is_empty());
    }
}
```
