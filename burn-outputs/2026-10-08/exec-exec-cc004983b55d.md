# Burn execution exec-cc004983b55d

- ts: 2026-10-08T20:15:24Z
- lane: nvidia
- task_id: task-acb7ea16dffd
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for tail_hash in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3446862ed8cb466f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21346
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-cc004983b55d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-cc004983b55d.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_tail_hash {
    use super::*;

    #[test]
    fn tail_hash_empty_returns_genesis() {
        let entries: [Map<String, Value>; 0] = [];
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn tail_hash_single_entry_returns_its_hash() {
        let mut e = Map::new();
        e.insert("hash".into(), Value::String("abc123".into()));
        let entries = [e];
        assert_eq!(tail_hash(&entries), "abc123");
    }

    #[test]
    fn tail_hash_multiple_entries_returns_last_hash() {
        let mut e1 = Map::new();
        e1.insert("hash".into(), Value::String("first".into()));
        let mut e2 = Map::new();
        e2.insert("hash".into(), Value::String("second".into()));
        let mut e3 = Map::new();
        e3.insert("hash".into(), Value::String("third".into()));
        let entries = [e1, e2, e3];
        assert_eq!(tail_hash(&entries), "third");
    }

    #[test]
    fn tail_hash_missing_hash_returns_genesis() {
        let mut e = Map::new();
        e.insert("foo".into(), Value::String("bar".into()));
        let entries = [e];
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn tail_hash_non_string_hash_returns_genesis() {
        let mut e = Map::new();
        e.insert("hash".into(), Value::Number(42.into()));
        let entries = [e];
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn tail_hash_empty_string_hash_is_honored() {
        let mut e = Map::new();
        e.insert("hash".into(), Value::String("".into()));
        let entries = [e];
        assert_eq!(tail_hash(&entries), "");
    }
}
```
