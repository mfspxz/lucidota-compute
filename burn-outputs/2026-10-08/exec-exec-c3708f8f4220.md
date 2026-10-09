# Burn execution exec-c3708f8f4220

- ts: 2026-10-08T20:26:08Z
- lane: nvidia
- task_id: task-55f907779117
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for tail_hash in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 96b6927d62895c25
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12024
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c3708f8f4220"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c3708f8f4220.txt

## Output excerpt

#[cfg(test)]
mod tests_tail_hash {
    use super::{tail_hash, GENESIS};
    use serde_json::{Map, Value};

    #[test]
    fn empty_slice_returns_genesis() {
        assert_eq!(tail_hash(&[]), GENESIS);
    }

    #[test]
    fn single_entry_with_hash_returns_that_hash() {
        let mut m = Map::new();
        m.insert("hash".into(), Value::String("abcd1234".into()));
        assert_eq!(tail_hash(&[m]), "abcd1234");
    }

    #[test]
    fn multiple_entries_uses_last_hash() {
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
    fn missing_hash_field_returns_genesis() {
        let mut m = Map::new();
        m.insert("other".into(), Value::String("value".into()));
        assert_eq!(tail_hash(&[m]), GENESIS);
    }

    #[test]
    fn non_string_hash_returns_genesis() {
        let mut m = Map::new();
        m.insert("hash".into(), Value::Number(999.into()));
        assert_eq!(tail_hash(&[m]), GENESIS);
    }

    #[test]
    fn adversarial_empty_string_hash_returns_empty() {
        let mut m = Map::new();
        m.insert("hash".into(), Value::String("".into()));
        assert_eq!(tail_hash(&[m]), "");
    }
}
