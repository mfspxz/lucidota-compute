# Burn execution exec-069ac2c9298a

- ts: 2026-10-08T20:29:49Z
- lane: nvidia
- task_id: task-7e439dd6f3fa
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for tail_hash in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3ba92e64255cf079
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 40416
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-069ac2c9298a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-069ac2c9298a.txt

## Output excerpt

#[cfg(test)]
mod tests_tail_hash {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn tail_hash_single_entry() {
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::String("abc123".to_string()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), "abc123");
    }

    #[test]
    fn tail_hash_multiple_entries() {
        let mut m1 = Map::new();
        m1.insert("hash".to_string(), Value::String("first".to_string()));
        let mut m2 = Map::new();
        m2.insert("hash".to_string(), Value::String("last".to_string()));
        let entries = vec![m1, m2];
        assert_eq!(tail_hash(&entries), "last");
    }

    #[test]
    fn tail_hash_empty_slice() {
        let entries: Vec<Map<String, Value>> = Vec::new();
        assert_eq!(tail_hash(&entries), super::GENESIS);
    }

    #[test]
    fn tail_hash_hash_not_string() {
        let mut m = Map::new();
        m.insert("hash".to_string(), Value::Number(42.into()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), super::GENESIS);
    }

    #[test]
    fn tail_hash_missing_hash_key() {
        let mut m = Map::new();
        m.insert("other".to_string(), Value::String("foo".to_string()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), super::GENESIS);
    }

    #[test]
    fn tail_hash_adversarial_hash() {
        let mut m = Map::new();
        // hash with unicode, newline, and null byte
        m.insert(
            "hash".to_string(),
            Value::String("😀\n\u{0000}🚀".to_string()),
        );
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), "😀\n\u{0000}🚀");
    }
}
