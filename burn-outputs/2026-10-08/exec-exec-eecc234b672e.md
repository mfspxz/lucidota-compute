# Burn execution exec-eecc234b672e

- ts: 2026-10-08T20:43:35Z
- lane: nvidia
- task_id: task-e2b6580b9eab
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for strf in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1947cc2ec606cc3d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11997
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-eecc234b672e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-eecc234b672e.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::{Map, Value, json};

    #[test]
    fn test_strf_returns_string_when_present() {
        let mut m = Map::new();
        m.insert("key".to_string(), Value::String("value".to_string()));
        assert_eq!(strf(&m, "key"), "value");
    }

    #[test]
    fn test_strf_returns_empty_when_key_missing() {
        let m = Map::new();
        assert_eq!(strf(&m, "missing"), "");
    }

    #[test]
    fn test_strf_returns_empty_when_value_not_string() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(42.into()));
        assert_eq!(strf(&m, "num"), "");
    }

    #[test]
    fn test_strf_handles_null_value() {
        let mut m = Map::new();
        m.insert("null".to_string(), Value::Null);
        assert_eq!(strf(&m, "null"), "");
    }

    #[test]
    fn test_strf_handles_bool_value() {
        let mut m = Map::new();
        m.insert("bool".to_string(), Value::Bool(true));
        assert_eq!(strf(&m, "bool"), "");
    }

    #[test]
    fn test_strf_adversarial_nested_structure() {
        let mut m = Map::new();
        // object value
        m.insert("obj".to_string(), json!({"a": 1}));
        assert_eq!(strf(&m, "obj"), "");
        // array value
        m.insert("arr".to_string(), json!([1, 2, 3]));
        assert_eq!(strf(&m, "arr"), "");
        // string that looks like JSON but is a string value
        m.insert("json_str".to_string(), Value::String("[1,2,3]".to_string()));
        assert_eq!(strf(&m, "json_str"), "[1,2,3]");
    }
}
