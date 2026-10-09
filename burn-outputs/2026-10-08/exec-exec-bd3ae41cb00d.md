# Burn execution exec-bd3ae41cb00d

- ts: 2026-10-08T20:30:41Z
- lane: nvidia
- task_id: task-746bd668b29d
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for strf in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f39fa2a88640fdad
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14130
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-bd3ae41cb00d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-bd3ae41cb00d.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::{Value, json};

    #[test]
    fn strf_returns_string_when_key_present() {
        let mut map = Map::new();
        map.insert("foo".to_string(), json!("bar"));
        assert_eq!(strf(&map, "foo"), "bar");
    }

    #[test]
    fn strf_returns_empty_when_key_missing() {
        let map = Map::new();
        assert_eq!(strf(&map, "missing"), "");
    }

    #[test]
    fn strf_returns_empty_when_value_not_string() {
        let mut map = Map::new();
        map.insert("num".to_string(), json!(42));
        assert_eq!(strf(&map, "num"), "");
    }

    #[test]
    fn strf_handles_empty_string_value() {
        let mut map = Map::new();
        map.insert("empty".to_string(), json!(""));
        assert_eq!(strf(&map, "empty"), "");
    }

    #[test]
    fn strf_handles_unicode_and_whitespace() {
        let mut map = Map::new();
        map.insert("uni".to_string(), json!("  🚀  "));
        assert_eq!(strf(&map, "uni"), "  🚀  ");
    }

    #[test]
    fn strf_resists_adversarial_key() {
        let mut map = Map::new();
        // NUL character inside a valid UTF‑8 string key
        map.insert("\u{0}".to_string(), json!("null"));
        assert_eq!(strf(&map, "\u{0}"), "null");
        // Very long key
        let long_key = "a".repeat(10_000);
        map.insert(long_key.clone(), json!("value"));
        assert_eq!(strf(&map, &long_key), "value");
    }
}
