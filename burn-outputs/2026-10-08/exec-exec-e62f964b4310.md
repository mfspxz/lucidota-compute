# Burn execution exec-e62f964b4310

- ts: 2026-10-08T20:39:10Z
- lane: nvidia
- task_id: task-dde03c17b07c
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for tail_hash in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5964d4f48dc57e11
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19617
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e62f964b4310"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e62f964b4310.txt

## Output excerpt

#[cfg(test)]
mod tests_tail_hash {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn empty_returns_genesis() {
        let entries: Vec<Map<String, Value>> = vec![];
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn returns_last_hash() {
        let mut a = Map::new();
        a.insert("hash".into(), Value::String("first".into()));
        let mut b = Map::new();
        b.insert("hash".into(), Value::String("second".into()));
        let entries = vec![a, b];
        assert_eq!(tail_hash(&entries), "second");
    }

    #[test]
    fn non_string_hash_returns_genesis() {
        let mut m = Map::new();
        m.insert("hash".into(), Value::Bool(true));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn missing_hash_returns_genesis() {
        let mut m = Map::new();
        m.insert("foo".into(), Value::String("bar".into()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), GENESIS);
    }

    #[test]
    fn large_vector_returns_last() {
        let mut entries = Vec::with_capacity(5000);
        for i in 0..5000 {
            let mut m = Map::new();
            m.insert("hash".into(), Value::String(format!("h{}", i)));
            entries.push(m);
        }
        assert_eq!(tail_hash(&entries), "h4999");
    }

    #[test]
    fn adversarial_unicode_hash() {
        let mut m = Map::new();
        m.insert("hash".into(), Value::String("✨🧠💥".into()));
        let entries = vec![m];
        assert_eq!(tail_hash(&entries), "✨🧠💥");
    }
}
