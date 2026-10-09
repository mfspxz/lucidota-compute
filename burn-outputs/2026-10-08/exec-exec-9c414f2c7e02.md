# Burn execution exec-9c414f2c7e02

- ts: 2026-10-08T21:11:45Z
- lane: nvidia
- task_id: task-6c04249b65af
- kind: testgen_rs (round 16)
- objective: generate 6 unit tests for tail_hash in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5567b6feaf680dee
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16595
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9c414f2c7e02"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9c414f2c7e02.txt

## Output excerpt

#[cfg(test)]
mod tests_tail_hash {
    use super::{tail_hash, GENESIS, Map, Value};

    #[test]
    fn empty_entries_returns_genesis() {
        let entries: Vec<Map<String, Value>> = Vec::new();
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn single_entry_with_hash_returns_that_hash() {
        let mut m = Map::new();
        m.insert("hash".into(), Value::String("abcd1234".into()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), "abcd1234");
    }

    #[test]
    fn tail_hash_from_last_entry_ignores_previous() {
        let mut first = Map::new();
        first.insert("hash".into(), Value::String("first".into()));
        let mut second = Map::new();
        second.insert("hash".into(), Value::String("second".into()));
        let mut third = Map::new();
        third.insert("foo".into(), Value::String("bar".into()));
        let entries = vec![first, second, third];
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn non_string_hash_falls_back_to_genesis() {
        let mut m = Map::new();
        m.insert("hash".into(), Value::Number(42.into()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn empty_string_hash_is_returned() {
        let mut m = Map::new();
        m.insert("hash".into(), Value::String("".into()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), "");
    }

    #[test]
    fn large_vector_tail_hash() {
        let mut entries = Vec::with_capacity(10_000);
        for i in 0..10_000 {
            let mut m = Map::new();
            m.insert("hash".into(), Value::String(format!("hash{:05}", i).into()));
            entries.push(m);
        }
        assert_eq!(tail_hash(&entries), "hash09999");
    }
}
