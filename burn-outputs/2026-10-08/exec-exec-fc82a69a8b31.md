# Burn execution exec-fc82a69a8b31

- ts: 2026-10-08T20:30:35Z
- lane: nvidia
- task_id: task-7561cd1e8db4
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for strf in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 81cd710043dffe1b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15917
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fc82a69a8b31"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fc82a69a8b31.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn strf_returns_string_when_key_present_and_string() {
        let mut m = Map::new();
        m.insert("foo".to_string(), Value::String("bar".to_string()));
        assert_eq!(strf(&m, "foo"), "bar");
    }

    #[test]
    fn strf_returns_empty_when_key_missing() {
        let m = Map::new();
        assert_eq!(strf(&m, "missing"), "");
    }

    #[test]
    fn strf_returns_empty_when_key_present_but_not_string() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(42.into()));
        assert_eq!(strf(&m, "num"), "");
        m.insert("bool".to_string(), Value::Bool(true));
        assert_eq!(strf(&m, "bool"), "");
        m.insert("null".to_string(), Value::Null);
        assert_eq!(strf(&m, "null"), "");
        m.insert("obj".to_string(), Value::Object(Map::new()));
        assert_eq!(strf(&m, "obj"), "");
        m.insert("arr".to_string(), Value::Array(vec![]));
        assert_eq!(strf(&m, "arr"), "");
    }

    #[test]
    fn strf_handles_empty_string_value() {
        let mut m = Map::new();
        m.insert("empty".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "empty"), "");
    }

    #[test]
    fn strf_handles_unicode_and_whitespace() {
        let mut m = Map::new();
        m.insert("unicode".to_string(), Value::String("🦀 rust 🚀".to_string()));
        assert_eq!(strf(&m, "unicode"), "🦀 rust 🚀");
        m.insert("spaces".to_string(), Value::String("  leading and trailing  ".to_string()));
        assert_eq!(strf(&m, "spaces"), "  leading and trailing  ");
    }

    #[test]
    fn strf_resists_hostile_input_with_null_bytes() {
        let mut m = Map::new();
        let hostile = String::from_utf8(vec![b'a', 0, b'b']).unwrap();
        m.insert("hostile".to_string(), Value::String(hostile.clone()));
        assert_eq!(strf(&m, "hostile"), hostile);
    }
}
