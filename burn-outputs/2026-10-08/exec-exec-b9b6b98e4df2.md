# Burn execution exec-b9b6b98e4df2

- ts: 2026-10-08T20:57:47Z
- lane: nvidia
- task_id: task-a608cf4eb61f
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for strf in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5b82766ec076de11
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14841
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b9b6b98e4df2"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b9b6b98e4df2.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn happy_path_present_string_returns_some() {
        let mut m = Map::new();
        m.insert("key".to_string(), Value::String("value".to_string()));
        assert_eq!(strf(&m, "key"), Some("value".to_string()));
    }

    #[test]
    fn happy_path_key_missing_returns_none() {
        let m: Map<String, Value> = Map::new();
        assert_eq!(strf(&m, "absent"), None);
    }

    #[test]
    fn happy_path_empty_string_value_returns_some_empty() {
        let mut m = Map::new();
        m.insert("empty".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "empty"), Some("".to_string()));
    }

    #[test]
    fn boundary_very_long_string_value() {
        let long = "x".repeat(10_000);
        let mut m = Map::new();
        m.insert("long".to_string(), Value::String(long.clone()));
        assert_eq!(strf(&m, "long"), Some(long));
    }

    #[test]
    fn error_path_non_string_value_returns_none() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(42.into()));
        assert_eq!(strf(&m, "num"), None);
    }

    #[test]
    fn error_path_null_bool_values_return_none() {
        let mut m = Map::new();
        m.insert("null".to_string(), Value::Null);
        m.insert("bool".to_string(), Value::Bool(true));
        assert_eq!(strf(&m, "null"), None);
        assert_eq!(strf(&m, "bool"), None);
    }

    #[test]
    fn adversarial_extremely_long_key() {
        let long_key = "k".repeat(10_000);
        let mut m = Map::new();
        m.insert(long_key.clone(), Value::String("short".to_string()));
        assert_eq!(strf(&m, &long_key), Some("short".to_string()));
    }
}
