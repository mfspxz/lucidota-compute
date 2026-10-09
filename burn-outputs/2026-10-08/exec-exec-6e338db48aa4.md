# Burn execution exec-6e338db48aa4

- ts: 2026-10-08T20:22:23Z
- lane: nvidia
- task_id: task-d1cac2da55c9
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for strf in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 08ff6d6216ae7fe9
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 26118
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6e338db48aa4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6e338db48aa4.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn strf_returns_some_when_key_present_string() {
        let mut m = Map::new();
        m.insert("foo".to_string(), Value::String("bar".to_string()));
        assert_eq!(strf(&m, "foo"), Some("bar".to_string()));
    }

    #[test]
    fn strf_returns_none_when_key_missing() {
        let m = Map::new();
        assert_eq!(strf(&m, "missing"), None);
    }

    #[test]
    fn strf_returns_none_when_value_not_string() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(42.into()));
        assert_eq!(strf(&m, "num"), None);
        m.insert("bool".to_string(), Value::Bool(true));
        assert_eq!(strf(&m, "bool"), None);
        m.insert("null".to_string(), Value::Null);
        assert_eq!(strf(&m, "null"), None);
        m.insert("obj".to_string(), Value::Object(Map::new()));
        assert_eq!(strf(&m, "obj"), None);
        m.insert("arr".to_string(), Value::Array(vec![]));
        assert_eq!(strf(&m, "arr"), None);
    }

    #[test]
    fn strf_handles_empty_string() {
        let mut m = Map::new();
        m.insert("empty".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "empty"), Some("".to_string()));
    }

    #[test]
    fn strf_handles_unicode_and_whitespace() {
        let mut m = Map::new();
        m.insert("unicode".to_string(), Value::String("🦀 rust 🚀".to_string()));
        assert_eq!(strf(&m, "unicode"), Some("🦀 rust 🚀".to_string()));
        m.insert("spaces".to_string(), Value::String("  \t\n  ".to_string()));
        assert_eq!(strf(&m, "spaces"), Some("  \t\n  ".to_string()));
    }

    #[test]
    fn strf_does_not_panic_on_huge_key() {
        let huge_key = "x".repeat(1_000_000);
        let mut m = Map::new();
        m.insert("normal".to_string(), Value::String("value".to_string()));
        assert_eq!(strf(&m, &huge_key), None);
    }
}
