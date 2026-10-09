# Burn execution exec-7cf3c26f04e7

- ts: 2026-10-08T20:46:55Z
- lane: nvidia
- task_id: task-a3fc0487746b
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for head_hash in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 26e81827dfdac360
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27616
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-7cf3c26f04e7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7cf3c26f04e7.txt

## Output excerpt

#[cfg(test)]
mod tests_head_hash {
    use super::*;
    use crate::store::GENESIS;
    use serde_json::{Value, Map};

    #[test]
    fn empty_entries_returns_genesis() {
        let entries: Vec<Map<String, Value>> = Vec::new();
        assert_eq!(head_hash(&entries), GENESIS);
    }

    #[test]
    fn last_entry_hash_string_returns_it() {
        let mut last = Map::new();
        last.insert("hash".to_string(), Value::String("abc123".to_string()));
        let entries = vec![Map::new(), last];
        assert_eq!(head_hash(&entries), "abc123");
    }

    #[test]
    fn missing_hash_fallback_to_genesis() {
        let mut last = Map::new();
        last.insert("other".to_string(), Value::String("foo".to_string()));
        let entries = vec![Map::new(), last];
        assert_eq!(head_hash(&entries), GENESIS);
    }

    #[test]
    fn hash_non_string_fallback_to_genesis() {
        let mut last = Map::new();
        last.insert("hash".to_string(), Value::Number(42.into()));
        let entries = vec![last];
        assert_eq!(head_hash(&entries), GENESIS);
    }

    #[test]
    fn hash_null_fallback_to_genesis() {
        let mut last = Map::new();
        last.insert("hash".to_string(), Value::Null);
        let entries = vec![last];
        assert_eq!(head_hash(&entries), GENESIS);
    }

    #[test]
    fn adversarial_large_slice_only_last_matters() {
        let mut entries = Vec::with_capacity(10_000);
        for i in 0..9_999 {
            let mut m = Map::new();
            m.insert("hash".to_string(), Value::String(format!("dummy{}", i)));
            entries.push(m);
        }
        let mut last = Map::new();
        last.insert("hash".to_string(), Value::String("real_hash".to_string()));
        entries.push(last);
        assert_eq!(head_hash(&entries), "real_hash");
    }
}
