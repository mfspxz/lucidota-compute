# Burn execution exec-c8c5c2d8ae3b

- ts: 2026-10-08T20:50:07Z
- lane: nvidia
- task_id: task-ef0aac638799
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for head_hash in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6e0386bb23e306ad
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25914
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c8c5c2d8ae3b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c8c5c2d8ae3b.txt

## Output excerpt

#[cfg(test)]
mod tests_head_hash {
    use super::head_hash;
    use crate::store::GENESIS;
    use serde_json::{Value, json};
    use std::collections::HashMap;

    type Map = HashMap<String, Value>;

    #[test]
    fn returns_last_hash_when_present() {
        let mut last = Map::new();
        last.insert("hash".into(), json!("abc123"));
        let entries = vec![Map::new(), last];
        assert_eq!(head_hash(&entries), "abc123");
    }

    #[test]
    fn returns_genesis_when_entries_empty() {
        let entries: Vec<Map> = vec![];
        assert_eq!(head_hash(&entries), GENESIS);
    }

    #[test]
    fn returns_genesis_when_last_lacks_hash_key() {
        let mut last = Map::new();
        last.insert("other".into(), json!(42));
        let entries = vec![Map::new(), last];
        assert_eq!(head_hash(&entries), GENESIS);
    }

    #[test]
    fn returns_genesis_when_hash_is_not_string() {
        let mut last = Map::new();
        last.insert("hash".into(), json!(true));
        let entries = vec![Map::new(), last];
        assert_eq!(head_hash(&entries), GENESIS);
    }

    #[test]
    fn returns_genesis_for_large_vector_missing_hash() {
        let mut v = Vec::with_capacity(10_000);
        for _ in 0..9_999 {
            v.push(Map::new());
        }
        let mut last = Map::new();
        last.insert("foo".into(), json!("bar"));
        v.push(last);
        assert_eq!(head_hash(&v), GENESIS);
    }

    #[test]
    fn adversarial_empty_string_hash_is_preserved() {
        let mut last = Map::new();
        last.insert("hash".into(), json!(""));
        let entries = vec![Map::new(), last];
        assert_eq!(head_hash(&entries), "");
    }
}
