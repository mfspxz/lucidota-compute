# Burn execution exec-48edac6bb6b8

- ts: 2026-10-08T20:51:16Z
- lane: nvidia
- task_id: task-6726ce7ec07d
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for strf in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 64744efcbdb2612f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15439
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-48edac6bb6b8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-48edac6bb6b8.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn happy_path_key_present_string() {
        let mut m = Map::new();
        m.insert("foo".to_string(), Value::String("bar".to_string()));
        assert_eq!(strf(&m, "foo"), Some("bar".to_string()));
    }

    #[test]
    fn happy_path_empty_string() {
        let mut m = Map::new();
        m.insert("foo".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "foo"), Some("".to_string()));
    }

    #[test]
    fn boundary_key_missing_or_wrong_type() {
        let mut m = Map::new();
        m.insert("foo".to_string(), Value::Number(42.into()));
        assert_eq!(strf(&m, "foo"), None);
        assert_eq!(strf(&m, "missing"), None);
        m.insert("null".to_string(), Value::Null);
        assert_eq!(strf(&m, "null"), None);
    }

    #[test]
    fn error_path_non_string_values() {
        let mut m = Map::new();
        m.insert("bool".to_string(), Value::Bool(true));
        m.insert("array".to_string(), Value::Array(vec![]));
        m.insert("object".to_string(), Value::Object(Map::new()));
        assert_eq!(strf(&m, "bool"), None);
        assert_eq!(strf(&m, "array"), None);
        assert_eq!(strf(&m, "object"), None);
    }

    #[test]
    fn error_path_null_and_number() {
        let mut m = Map::new();
        m.insert("n".to_string(), Value::Null);
        m.insert("num".to_string(), Value::Number(3.14.into()));
        assert_eq!(strf(&m, "n"), None);
        assert_eq!(strf(&m, "num"), None);
    }

    #[test]
    fn adversarial_long_and_weird_strings() {
        let mut m = Map::new();
        let long = "x".repeat(1_000_000);
        m.insert("long".to_string(), Value::String(long.clone()));
        assert_eq!(strf(&m, "long"), Some(long));
        let weird = "\0\u{1F600}\u{0308}";
        m.insert("weird".to_string(), Value::String(weird.to_string()));
        assert_eq!(strf(&m, "weird"), Some(weird.to_string()));
        let key = "😀🚀";
        m.insert(key.to_string(), Value::String("value".to_string()));
        assert_eq!(strf(&m, key), Some("value".to_string()));
    }
}
