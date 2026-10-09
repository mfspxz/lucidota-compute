# Burn execution exec-b65eb7a2095f

- ts: 2026-10-08T20:34:04Z
- lane: nvidia
- task_id: task-bba70f82149c
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for strf in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4b67be55f9632e27
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23663
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b65eb7a2095f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b65eb7a2095f.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::strf;
    use serde_json::{Map, Value};

    #[test]
    fn happy_path_string_value() {
        let mut m = Map::new();
        m.insert("k".to_string(), Value::String("hello".into()));
        assert_eq!(strf(&m, "k"), "hello");
    }

    #[test]
    fn happy_path_empty_string_value() {
        let mut m = Map::new();
        m.insert("k".to_string(), Value::String("".into()));
        assert_eq!(strf(&m, "k"), "");
    }

    #[test]
    fn happy_path_unicode_string() {
        let mut m = Map::new();
        m.insert("k".to_string(), Value::String("🦀 rust 🚀".into()));
        assert_eq!(strf(&m, "k"), "🦀 rust 🚀");
    }

    #[test]
    fn error_path_missing_key_returns_empty() {
        let m: Map<String, Value> = Map::new();
        assert_eq!(strf(&m, "missing"), "");
    }

    #[test]
    fn error_path_non_string_value_returns_empty() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(42.into()));
        assert_eq!(strf(&m, "num"), "");
        m.insert("bool".to_string(), Value::Bool(true));
        assert_eq!(strf(&m, "bool"), "");
        m.insert("null".to_string(), Value::Null);
        assert_eq!(strf(&m, "null"), "");
        m.insert("arr".to_string(), Value::Array(vec![Value::String("x".into())]));
        assert_eq!(strf(&m, "arr"), "");
        m.insert("obj".to_string(), Value::Map(Map::new()));
        assert_eq!(strf(&m, "obj"), "");
    }

    #[test]
    fn adversarial_hostile_input() {
        let key = "🔟\u{200b}🔟".repeat(500);
        let value = "\n\t\r\u{0000}".repeat(200);
        let mut m = Map::new();
        m.insert(key.clone(), Value::String(value.clone()));
        assert_eq!(strf(&m, &key), value);
        let mut wrong_key = key.clone();
        wrong_key.push('x');
        assert_eq!(strf(&m, &wrong_key), "");
    }
}
