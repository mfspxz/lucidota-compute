# Burn execution exec-5bbbecbfaf5c

- ts: 2026-10-08T21:05:17Z
- lane: nvidia
- task_id: task-1b24030cb373
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for tail_hash in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3bd0ada078354e75
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23803
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5bbbecbfaf5c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5bbbecbfaf5c.txt

## Output excerpt

#[cfg(test)]
mod tests_tail_hash {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn empty_slice_returns_genesis() {
        let entries: &[Map<String, Value>] = &[];
        assert_eq!(tail_hash(entries), GENESIS);
    }

    #[test]
    fn single_entry_with_hash_returns_its_hash() {
        let mut m = Map::new();
        m.insert("hash".into(), Value::String("deadbeef".into()));
        let entries = [m];
        assert_eq!(tail_hash(&entries), "deadbeef");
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
    fn missing_hash_in_last_entry_returns_genesis() {
        let mut m = Map::new();
        m.insert("hash".into(), Value::String("prev".into()));
        let mut last = Map::new(); // no hash field
        let entries = [m, last];
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn non_string_hash_value_returns_genesis() {
        let mut m = Map::new();
        m.insert("hash".into(), Value::Number(123.into()));
        let entries = [m];
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn adversarial_large_input_and_unicode_hash() {
        let mut entries = Vec::with_capacity(5000);
        for i in 0..5000 {
            let mut m = Map::new();
            // Unicode hash including emoji and space
            m.insert(
                "hash".into(),
                Value::String(format!("hash-😀-{}-{}", i, "∞").into()),
            );
            entries.push(m);
        }
        let expected = format!("hash-😀-{}-{}", 4999, "∞");
        assert_eq!(tail_hash(&entries), expected);
    }
}
