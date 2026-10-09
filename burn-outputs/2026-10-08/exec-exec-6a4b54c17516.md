# Burn execution exec-6a4b54c17516

- ts: 2026-10-08T21:01:09Z
- lane: nvidia
- task_id: task-f4cf94c1cec6
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for strf in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8b32d12ab1eb3124
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19879
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6a4b54c17516"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6a4b54c17516.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn strf_returns_some_for_string() {
        let mut m = Map::new();
        m.insert("foo".to_string(), Value::String("bar".to_string()));
        assert_eq!(strf(&m, "foo"), Some("bar".to_string()));
    }

    #[test]
    fn strf_returns_some_for_empty_string() {
        let mut m = Map::new();
        m.insert("empty".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "empty"), Some("".to_string()));
    }

    #[test]
    fn strf_returns_some_for_unicode() {
        let mut m = Map::new();
        m.insert("unicode".to_string(), Value::String("🦀 rust".to_string()));
        assert_eq!(strf(&m, "unicode"), Some("🦀 rust".to_string()));
    }

    #[test]
    fn strf_returns_none_when_key_missing() {
        let mut m = Map::new();
        m.insert("present".to_string(), Value::String("yes".to_string()));
        assert_eq!(strf(&m, "missing"), None);
    }

    #[test]
    fn strf_returns_none_when_value_not_string() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(42.into()));
        assert_eq!(strf(&m, "num"), None);
    }

    #[test]
    fn strf_adversarial_long_and_nonstring() {
        let mut m = Map::new();
        let huge = "x".repeat(10_000_000);
        m.insert("huge".to_string(), Value::String(huge.clone()));
        assert_eq!(strf(&m, "huge"), Some(huge));
        m.insert("obj".to_string(), Value::Object(Map::new()));
        assert_eq!(strf(&m, "obj"), None);
        m.insert("null".to_string(), Value::Null);
        assert_eq!(strf(&m, "null"), None);
    }
}
