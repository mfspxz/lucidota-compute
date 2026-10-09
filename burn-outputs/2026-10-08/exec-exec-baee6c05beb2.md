# Burn execution exec-baee6c05beb2

- ts: 2026-10-08T21:08:25Z
- lane: nvidia
- task_id: task-5930bffd2ffc
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for tail_hash in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d1acb9d6d8e1852f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15208
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-baee6c05beb2"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-baee6c05beb2.txt

## Output excerpt

#[cfg(test)]
mod tests_tail_hash {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn test_tail_hash_empty() {
        let entries: Map<String, Value> = Map::new();
        assert_eq!(tail_hash(&[entries]), GENESIS);
    }

    #[test]
    fn test_tail_hash_single() {
        let mut m = Map::new();
        m.insert("hash".into(), Value::String("abc123".into()));
        assert_eq!(tail_hash(&[m]), "abc123");
    }

    #[test]
    fn test_tail_hash_multiple() {
        let mut first = Map::new();
        first.insert("hash".into(), Value::String("first".into()));
        let mut second = Map::new();
        second.insert("hash".into(), Value::String("second".into()));
        let mut third = Map::new();
        third.insert("hash".into(), Value::String("third".into()));
        let entries = [first, second, third];
        assert_eq!(tail_hash(&entries), "third");
    }

    #[test]
    fn test_tail_hash_missing_hash_field() {
        let mut m = Map::new();
        m.insert("foo".into(), Value::String("bar".into()));
        assert_eq!(tail_hash(&[m]), GENESIS);
    }

    #[test]
    fn test_tail_hash_hash_not_string() {
        let mut m = Map::new();
        m.insert("hash".into(), Value::Number(42.into()));
        assert_eq!(tail_hash(&[m]), GENESIS);
    }

    #[test]
    fn test_tail_hash_adversarial_hostile() {
        // Large vector with mixed valid/invalid entries; ensure no panic and correct last valid hash.
        let mut entries = Vec::with_capacity(10_000);
        for i in 0..9_998 {
            let mut m = Map::new();
            m.insert("hash".into(), Value::String(format!("hash{}", i)));
            entries.push(m);
        }
        // Insert a non‑string hash at the second‑last position
        let mut bad = Map::new();
        bad.insert("hash".into(), Value::Bool(true));
        entries.push(bad);
        // Final valid hash
        let mut good = Map::new();
        good.insert("hash".into(), Value::String("final_good".into()));
        entries.push(good);

        assert_eq!(tail_hash(&entries), "final_good");
    }
}
