# Burn execution exec-69a4875de6f2

- ts: 2026-10-08T20:58:33Z
- lane: nvidia
- task_id: task-634ce4b47ab8
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for tail_hash in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 00f50687d9a3560b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14403
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-69a4875de6f2"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-69a4875de6f2.txt

## Output excerpt

#[cfg(test)]
mod tests_tail_hash {
    use super::{tail_hash, GENESIS};
    use serde_json::{Map, Value};

    #[test]
    fn empty_slice_returns_genesis() {
        let entries: Vec<Map<String, Value>> = Vec::new();
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn single_entry_with_hash_returns_its_hash() {
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::String("deadbeef".to_string()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), "deadbeef");
    }

    #[test]
    fn multiple_entries_returns_last_hash() {
        let mut first = Map::new();
        first.insert("hash".to_string(), Value::String("aaaa".to_string()));
        let mut second = Map::new();
        second.insert("hash".to_string(), Value::String("bbbb".to_string()));
        let mut third = Map::new();
        third.insert("hash".to_string(), Value::String("cccc".to_string()));
        let entries = vec![first, second, third];
        assert_eq!(tail_hash(&entries), "cccc");
    }

    #[test]
    fn missing_hash_field_returns_genesis() {
        let mut m = Map::new();
        m.insert("foo".to_string(), Value::String("bar".to_string()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn non_string_hash_value_returns_genesis() {
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::Number(123.into()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn adversarial_large_input_and_extreme_hash() {
        // Build a large vector; only the last entry's hash matters.
        let mut entries = Vec::with_capacity(10_000);
        for i in 0..9_999 {
            let mut m = Map::new();
            m.insert("hash".to_string(), Value::String(format!("hash{}", i)));
            entries.push(m);
        }
        let mut last = Map::new();
        let huge_hash = "z".repeat(1_000_000); // 1 MB string
        last.insert("hash".to_string(), Value::String(huge_hash.clone()));
        entries.push(last);
        assert_eq!(tail_hash(&entries), huge_hash);
    }
}
