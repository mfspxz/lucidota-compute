# Burn execution exec-b47455cc3a60

- ts: 2026-10-08T21:07:41Z
- lane: nvidia
- task_id: task-3264882b7f20
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for strf in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3cf20c38f2c337f3
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14809
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b47455cc3a60"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b47455cc3a60.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn test_strf_present_string() {
        let mut m: Map<String, Value> = Map::new();
        m.insert("foo".to_string(), Value::String("bar".to_string()));
        assert_eq!(strf(&m, "foo"), Some("bar".to_string()));
    }

    #[test]
    fn test_strf_present_non_string() {
        let mut m: Map<String, Value> = Map::new();
        m.insert("num".to_string(), Value::Number(42.into()));
        assert_eq!(strf(&m, "num"), None);
    }

    #[test]
    fn test_strf_missing_key() {
        let m: Map<String, Value> = Map::new();
        assert_eq!(strf(&m, "missing"), None);
    }

    #[test]
    fn test_strf_empty_string_value() {
        let mut m: Map<String, Value> = Map::new();
        m.insert("empty".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "empty"), Some("".to_string()));
    }

    #[test]
    fn test_strf_unicode_string() {
        let mut m: Map<String, Value> = Map::new();
        m.insert("unicode".to_string(), Value::String("🦀 rust 🚀".to_string()));
        assert_eq!(strf(&m, "unicode"), Some("🦀 rust 🚀".to_string()));
    }

    #[test]
    fn test_strf_adversarial_input() {
        // adversarial: empty key, non‑string value
        let mut m: Map<String, Value> = Map::new();
        m.insert("".to_string(), Value::Object(Map::new()));
        assert_eq!(strf(&m, ""), None);
        // very long key
        let long_key = "a".repeat(10_000);
        m.insert(long_key.clone(), Value::String("value".to_string()));
        assert_eq!(strf(&m, &long_key), Some("value".to_string()));
    }
}
