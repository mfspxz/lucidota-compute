# Burn execution exec-57134dff5bd3

- ts: 2026-10-08T21:06:15Z
- lane: nvidia
- task_id: task-5fc8784854ec
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for head_hash in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 977e5bd6990f7f0b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12262
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-57134dff5bd3"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-57134dff5bd3.txt

## Output excerpt

#[cfg(test)]
mod tests_head_hash {
    use super::head_hash;
    use crate::store::GENESIS;
    use serde_json::{Map, Value};

    fn m(kv: &[(&str, Value)]) -> Map<String, Value> {
        kv.iter()
            .cloned()
            .map(|(k, v)| (k.to_string(), v))
            .collect()
    }

    #[test]
    fn test_head_hash_empty_returns_genesis() {
        // Happy‑path: empty slice → genesis hash
        let entries: Vec<Map<String, Value>> = vec![];
        assert_eq!(head_hash(&entries), GENESIS);
        // Deterministic CI check: assert_eq compares strings exactly
    }

    #[test]
    fn test_head_hash_single_entry_uses_its_hash() {
        // Happy‑path: one entry with a string hash
        let entries = vec![m(&[("hash", Value::String("abc123".into()))])];
        assert_eq!(head_hash(&entries), "abc123");
        // Deterministic CI check: exact string match
    }

    #[test]
    fn test_head_hash_multiple_entries_uses_last() {
        // Happy‑path: last entry’s hash wins
        let entries = vec![
            m(&[("hash", Value::String("first".into()))]),
            m(&[("hash", Value::String("second".into()))]),
            m(&[("hash", Value::String("winner".into()))]),
        ];
        assert_eq!(head_hash(&entries), "winner");
        // Deterministic CI check: exact string match
    }

    #[test]
    fn test_head_hash_missing_hash_falls_back_to_genesis() {
        // Error‑path: entry lacks "hash" key → genesis
        let entries = vec![m(&[("other", Value::String("x".into()))])];
        assert_eq!(head_hash(&entries), GENESIS);
        // Deterministic CI check: compare to known genesis constant
    }

    #[test]
    fn test_head_hash_non_string_hash_falls_back_to_genesis() {
        // Error‑path: hash present but not a string (e.g., number) → genesis
        let entries = vec![m(&[("hash", Value::Number(42.into()))])];
        assert_eq!(head_hash(&entries), GENESIS);
        // Deterministic CI check: compare to genesis constant
    }

    #[test]
    fn test_head_hash_adversarial_long_hash_does_not_panic() {
        // Adversarial: extremely long hash string (hostile caller)
        let long = "x".repeat(1_000_000);
        let entries = vec![m(&[("hash", Value::String(long.clone()))])];
        assert_eq!(head_hash(&entries), long);
        // Deterministic CI check: assert_eq validates full length without panic
    }
}
