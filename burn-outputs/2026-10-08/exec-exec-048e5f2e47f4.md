# Burn execution exec-048e5f2e47f4

- ts: 2026-10-08T20:26:33Z
- lane: nvidia
- task_id: task-82b8756de2f3
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for str_field in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e5b21495422226ba
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11850
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-048e5f2e47f4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-048e5f2e47f4.txt

## Output excerpt

#[cfg(test)]
mod tests_str_field {
    use super::str_field;
    use serde_json::{Map, Value};

    #[test]
    fn test_happy_path() {
        let mut m = Map::new();
        m.insert("name".to_string(), Value::String("Alice".to_string()));
        let res = str_field(&m, "name", 10);
        assert_eq!(res, Ok("Alice".to_string()));
    }

    #[test]
    fn test_empty_string() {
        let mut m = Map::new();
        m.insert("empty".to_string(), Value::String("".to_string()));
        let res = str_field(&m, "empty", 5);
        assert_eq!(res, Ok("".to_string()));
    }

    #[test]
    fn test_whitespace() {
        let mut m = Map::new();
        m.insert("ws".to_string(), Value::String("  \t\n".to_string()));
        let res = str_field(&m, "ws", 7);
        assert_eq!(res, Ok("  \t\n".to_string()));
    }

    #[test]
    fn test_missing_field() {
        let m = Map::new();
        let res = str_field(&m, "missing", 3);
        assert!(res.is_err());
        let err = res.unwrap_err();
        assert!(err.contains("line 3: missing required field \"missing\""));
    }

    #[test]
    fn test_non_string_value() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(42.into()));
        let res = str_field(&m, "num", 12);
        assert!(res.is_err());
        let err = res.unwrap_err();
        assert!(err.contains("line 12: missing required field \"num\""));
    }

    #[test]
    fn test_adversarial_null_and_unicode() {
        let mut m = Map::new();
        m.insert("null".to_string(), Value::Null);
        m.insert("unicode".to_string(), Value::String("😀🚀".to_string()));
        let res_null = str_field(&m, "null", 1);
        assert!(res_null.is_err());
        let err_null = res_null.unwrap_err();
        assert!(err_null.contains("line 1: missing required field \"null\""));
        let res_uni = str_field(&m, "unicode", 2);
        assert_eq!(res_uni, Ok("😀🚀".to_string()));
        let long_key = "a".repeat(10_000);
        m.insert(long_key.clone(), Value::String("value".to_string()));
        let res_long = str_field(&m, &long_key, 3);
        assert_eq!(res_long, Ok("value".to_string()));
    }
}
