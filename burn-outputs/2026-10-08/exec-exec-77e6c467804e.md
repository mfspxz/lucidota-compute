# Burn execution exec-77e6c467804e

- ts: 2026-10-08T20:33:46Z
- lane: nvidia
- task_id: task-7820873cfa79
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for strf in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5987c66b2123e945
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13533
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-77e6c467804e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-77e6c467804e.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::strf;
    use serde_json::{Map, Value};

    #[test]
    fn happy_path_string_value() {
        let mut m = Map::new();
        m.insert("k".to_string(), Value::String("xyz".to_string()));
        assert_eq!(strf(&m, "k"), "xyz");
    }

    #[test]
    fn happy_path_empty_string_value() {
        let mut m = Map::new();
        m.insert("k".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "k"), "");
    }

    #[test]
    fn boundary_missing_key() {
        let mut m = Map::new();
        m.insert("other".to_string(), Value::String("foo".to_string()));
        assert_eq!(strf(&m, "absent"), "");
    }

    #[test]
    fn error_path_non_string_values() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(123.into()));
        assert_eq!(strf(&m, "num"), "");
        m.insert("bool".to_string(), Value::Bool(false));
        assert_eq!(strf(&m, "bool"), "");
        m.insert("null".to_string(), Value::Null);
        assert_eq!(strf(&m, "null"), "");
        m.insert("obj".to_string(), Value::Object(Map::new()));
        assert_eq!(strf(&m, "obj"), "");
        m.insert("arr".to_string(), Value::Array(vec![]));
        assert_eq!(strf(&m, "arr"), "");
    }

    #[test]
    fn adversarial_empty_key_with_value() {
        // Empty string as a key is allowed; ensure lookup works and does not panic.
        let mut m = Map::new();
        m.insert("".to_string(), Value::String("retrieved".to_string()));
        assert_eq!(strf(&m, ""), "retrieved");
        // Also confirm that a non‑string value for the empty key yields empty string.
        m.insert("".to_string(), Value::Number(999.into()));
        assert_eq!(strf(&m, ""), "");
    }
}
