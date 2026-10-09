# Burn execution exec-89e32ba01ec5

- ts: 2026-10-08T20:42:29Z
- lane: nvidia
- task_id: task-eb50b9101bd3
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for tail_hash in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f69ac3cfbc5bc707
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22927
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-89e32ba01ec5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-89e32ba01ec5.txt

## Output excerpt

#[cfg(test)]
mod tests_tail_hash {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn empty_entries_returns_genesis() {
        let entries: Vec<Map<String, Value>> = Vec::new();
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn single_entry_with_hash_returns_that_hash() {
        let mut m = Map::new();
        m.insert("hash".into(), Value::String("abc123".into()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), "abc123");
    }

    #[test]
    fn multiple_entries_returns_last_hash() {
        let mut m1 = Map::new();
        m1.insert("hash".into(), Value::String("first".into()));
        let mut m2 = Map::new();
        m2.insert("hash".into(), Value::String("second".into()));
        let mut m3 = Map::new();
        m3.insert("hash".into(), Value::String("third".into()));
        let entries = vec![m1, m2, m3];
        assert_eq!(tail_hash(&entries), "third");
    }

    #[test]
    fn entry_with_non_string_hash_falls_back_to_genesis() {
        let mut m = Map::new();
        m.insert("hash".into(), Value::Number(42.into()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn entry_missing_hash_key_falls_back_to_genesis() {
        let mut m = Map::new();
        m.insert("foo".into(), Value::String("bar".into()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn adversarial_large_vector_with_mixed_types() {
        let mut entries = Vec::with_capacity(10_000);
        for i in 0..10_000 {
            let mut m = Map::new();
            if i % 3 == 0 {
                m.insert("hash".into(), Value::String(format!("hash{}", i)));
            } else if i % 3 == 1 {
                m.insert("hash".into(), Value::Object(Map::new()));
            } else {
                m.insert("other".into(), Value::Bool(true));
            }
            entries.push(m);
        }
        let expected = format!("hash{}", 9999);
        assert_eq!(tail_hash(&entries), expected);
    }
}
