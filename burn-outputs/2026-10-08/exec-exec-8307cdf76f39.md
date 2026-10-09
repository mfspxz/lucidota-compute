# Burn execution exec-8307cdf76f39

- ts: 2026-10-08T20:30:35Z
- lane: nvidia
- task_id: task-5595115bd102
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for head_hash in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6f91128072342f96
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17987
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8307cdf76f39"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8307cdf76f39.txt

## Output excerpt

#[cfg(test)]
mod tests_head_hash {
    use super::{head_hash, store};
    use serde_json::{json, Value};
    use std::collections::BTreeMap;

    type Map = BTreeMap<String, Value>;

    #[test]
    fn empty_entries_returns_genesis() {
        let entries: Vec<Map> = vec![];
        assert_eq!(head_hash(&entries), store::GENESIS);
    }

    #[test]
    fn single_entry_with_hash_returns_that_hash() {
        let mut m = Map::new();
        m.insert("hash".to_string(), json!("abc123"));
        let entries = vec![m];
        assert_eq!(head_hash(&entries), "abc123");
    }

    #[test]
    fn multiple_entries_uses_last_hash() {
        let mut first = Map::new();
        first.insert("hash".to_string(), json!("first"));
        let mut second = Map::new();
        second.insert("hash".to_string(), json!("second"));
        let mut third = Map::new();
        third.insert("hash".to_string(), json!("last"));
        let entries = vec![first, second, third];
        assert_eq!(head_hash(&entries), "last");
    }

    #[test]
    fn missing_hash_falls_back_to_genesis() {
        let mut m = Map::new();
        m.insert("other".to_string(), json!("value"));
        let entries = vec![m];
        assert_eq!(head_hash(&entries), store::GENESIS);
    }

    #[test]
    fn non_string_hash_falls_back_to_genesis() {
        let mut m = Map::new();
        m.insert("hash".to_string(), json!(42)); // not a string
        let entries = vec![m];
        assert_eq!(head_hash(&entries), store::GENESIS);
    }

    #[test]
    fn adversarial_large_input_does_not_panic() {
        let mut entries = Vec::with_capacity(1_000_000);
        for i in 0..1_000_000 {
            let mut m = Map::new();
            m.insert("hash".to_string(), json!(format!("hash{}", i)));
            entries.push(m);
        }
        assert_eq!(head_hash(&entries), "hash999999");
    }
}
