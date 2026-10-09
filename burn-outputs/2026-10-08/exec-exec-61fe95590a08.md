# Burn execution exec-61fe95590a08

- ts: 2026-10-08T20:59:43Z
- lane: nvidia
- task_id: task-4f55f252c4d9
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for head_hash in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2030cabe62423ed3
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14693
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-61fe95590a08"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-61fe95590a08.txt

## Output excerpt

#[cfg(test)]
mod tests_head_hash {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn empty_entries_returns_genesis() {
        let entries: Vec<Map<String, Value>> = vec![];
        assert_eq!(head_hash(&entries), store::GENESIS);
    }

    #[test]
    fn single_entry_with_hash_returns_that_hash() {
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::String("abc123".to_string()));
        let entries = vec![m];
        assert_eq!(head_hash(&entries), "abc123");
    }

    #[test]
    fn multiple_entries_returns_last_hash() {
        let mut m1 = Map::new();
        m1.insert("hash".to_string(), Value::String("first".to_string()));
        let mut m2 = Map::new();
        m2.insert("hash".to_string(), Value::String("second".to_string()));
        let entries = vec![m1, m2];
        assert_eq!(head_hash(&entries), "second");
    }

    #[test]
    fn missing_hash_falls_back_to_genesis() {
        let mut m = Map::new();
        m.insert("other".to_string(), Value::String("value".to_string()));
        let entries = vec![m];
        assert_eq!(head_hash(&entries), store::GENESIS);
    }

    #[test]
    fn non_string_hash_falls_back_to_genesis() {
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::Number(42.into()));
        let entries = vec![m];
        assert_eq!(head_hash(&entries), store::GENESIS);
    }

    #[test]
    fn adversarial_long_vector_and_malformed_hash() {
        let mut entries = Vec::with_capacity(10_000);
        for i in 0..9_999 {
            let mut m = Map::new();
            m.insert("hash".to_string(), Value::String(format!("hash{}", i)));
            entries.push(m);
        }
        let mut last = Map::new();
        last.insert("hash".to_string(), Value::String("".to_string()));
        entries.push(last);
        assert_eq!(head_hash(&entries), "");
    }
}
