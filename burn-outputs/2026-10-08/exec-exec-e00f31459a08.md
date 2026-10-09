# Burn execution exec-e00f31459a08

- ts: 2026-10-08T20:40:22Z
- lane: nvidia
- task_id: task-a22b324b98bf
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for head_hash in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3bd1fdd20645d1c3
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23412
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e00f31459a08"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e00f31459a08.txt

## Output excerpt

#[cfg(test)]
mod tests_head_hash {
    use super::*;
    use serde_json::{json, Map, Value};

    fn make_entry(hash: impl Into<Value>) -> Map<String, Value> {
        let mut m = Map::new();
        m.insert("hash".to_string(), hash.into());
        m
    }

    #[test]
    fn empty_slice_returns_genesis() {
        let entries: Vec<Map<String, Value>> = Vec::new();
        assert_eq!(head_hash(&entries), super::store::GENESIS.to_string());
    }

    #[test]
    fn single_entry_returns_its_hash() {
        let entries = vec![make_entry("abc123")];
        assert_eq!(head_hash(&entries), "abc123");
    }

    #[test]
    fn multiple_entries_returns_last_hash() {
        let entries = vec![
            make_entry("first"),
            make_entry("second"),
            make_entry("last_hash"),
        ];
        assert_eq!(head_hash(&entries), "last_hash");
    }

    #[test]
    fn null_hash_value_fallback_to_genesis() {
        let entries = vec![make_entry(Value::Null)];
        assert_eq!(head_hash(&entries), super::store::GENESIS.to_string());
    }

    #[test]
    fn object_hash_value_fallback_to_genesis() {
        let mut m = Map::new();
        m.insert("hash".to_string(), json!({ "nested": true }));
        let entries = vec![m];
        assert_eq!(head_hash(&entries), super::store::GENESIS.to_string());
    }

    #[test]
    fn adversarial_hash_with_unicode_and_null_byte() {
        let hash = "☃\0hash";
        let entries = vec![make_entry(hash)];
        assert_eq!(head_hash(&entries), hash);
    }
}
