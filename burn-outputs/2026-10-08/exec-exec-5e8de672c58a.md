# Burn execution exec-5e8de672c58a

- ts: 2026-10-08T20:52:24Z
- lane: nvidia
- task_id: task-9c6f57deb993
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for str_field in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 84ea85093aee3e7e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11683
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5e8de672c58a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5e8de672c58a.txt

## Output excerpt

#[cfg(test)]
mod tests_str_field {
    use super::{str_field, Map, Value};

    #[test]
    fn test_str_field_happy_basic() {
        let mut m = Map::new();
        m.insert("name".to_string(), Value::String("Alice".to_string()));
        assert_eq!(str_field(&m, "name", 10), Ok("Alice".to_string()));
    }

    #[test]
    fn test_str_field_happy_empty_string() {
        let mut m = Map::new();
        m.insert("empty".to_string(), Value::String("".to_string()));
        assert_eq!(str_field(&m, "empty", 5), Ok("".to_string()));
    }

    #[test]
    fn test_str_field_happy_unicode() {
        let mut m = Map::new();
        m.insert("unicode".to_string(), Value::String("🦀rust".to_string()));
        assert_eq!(str_field(&m, "unicode", 0), Ok("🦀rust".to_string()));
    }

    #[test]
    fn test_str_field_error_missing() {
        let m = Map::new();
        assert_eq!(
            str_field(&m, "missing", 42),
            Err("line 42: missing required field \"missing\"".to_string())
        );
    }

    #[test]
    fn test_str_field_error_wrong_type() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(123.into()));
        assert_eq!(
            str_field(&m, "num", 7),
            Err("line 7: missing required field \"num\"".to_string())
        );
    }

    #[test]
    fn test_str_field_adversarial_hostile_key() {
        let mut m = Map::new();
        m.insert("good".to_string(), Value::String("value".to_string()));
        let hostile_key = std::ffi::CString::new("hostile\0key")
            .unwrap()
            .into_string()
            .unwrap();
        assert_eq!(
            str_field(&m, &hostile_key, 999),
            Err(format!("line 999: missing required field {:?}", hostile_key))
        );
    }
}
