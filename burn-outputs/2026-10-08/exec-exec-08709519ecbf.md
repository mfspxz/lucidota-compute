# Burn execution exec-08709519ecbf

- ts: 2026-10-08T20:33:01Z
- lane: nvidia
- task_id: task-490fc3fd2b30
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for str_field in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: df8f805a42f492d5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12234
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-08709519ecbf"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-08709519ecbf.txt

## Output excerpt

#[cfg(test)]
mod tests_str_field {
    use super::str_field;
    use serde_json::{Map, Value};

    #[test]
    fn test_happy_path_simple() {
        let mut m = Map::new();
        m.insert("name".to_string(), Value::String("Alice".to_string()));
        assert_eq!(str_field(&m, "name", 10).unwrap(), "Alice");
    }

    #[test]
    fn test_happy_path_empty_string() {
        let mut m = Map::new();
        m.insert("empty".to_string(), Value::String("".to_string()));
        assert_eq!(str_field(&m, "empty", 5).unwrap(), "");
    }

    #[test]
    fn test_happy_path_very_long() {
        let long = "x".repeat(10_000);
        let mut m = Map::new();
        m.insert("long".to_string(), Value::String(long.clone()));
        assert_eq!(str_field(&m, "long", 0).unwrap(), long);
    }

    #[test]
    fn test_error_missing_field() {
        let m: Map<String, Value> = Map::new();
        let err = str_field(&m, "missing", 42).unwrap_err();
        assert!(err.contains("line 42: missing required field \"missing\""));
    }

    #[test]
    fn test_error_wrong_type() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(serde_json::Number::from(123)));
        let err = str_field(&m, "num", 7).unwrap_err();
        assert!(err.contains("line 7: missing required field \"num\""));
    }

    #[test]
    fn test_adversarial_hostile_input() {
        let mut m = Map::new();
        let hostile = "Hello\u{0000}World\n🚀".to_string();
        m.insert("hostile".to_string(), Value::String(hostile.clone()));
        assert_eq!(str_field(&m, "hostile", 999).unwrap(), hostile);
    }
}
