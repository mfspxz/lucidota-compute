# Burn execution exec-a5a2cc449c3d

- ts: 2026-10-08T20:36:12Z
- lane: nvidia
- task_id: task-b226f795a4a5
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for str_field in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 24ac10373b72b1b7
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 9180
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a5a2cc449c3d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a5a2cc449c3d.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_str_field {
    use super::str_field;
    use serde_json::{Map, Value};

    #[test]
    fn happy_path_present_field() {
        let mut m = Map::new();
        m.insert("name".to_string(), Value::String("Alice".to_string()));
        assert_eq!(str_field(&m, "name", 42).unwrap(), "Alice");
    }

    #[test]
    fn happy_path_empty_string() {
        let mut m = Map::new();
        m.insert("empty".to_string(), Value::String("".to_string()));
        assert_eq!(str_field(&m, "empty", 0).unwrap(), "");
    }

    #[test]
    fn happy_path_whitespace_and_unicode() {
        let mut m = Map::new();
        m.insert(
            "note".to_string(),
            Value::String("  \t\nこんにちは🚀  ".to_string()),
        );
        assert_eq!(
            str_field(&m, "note", 99).unwrap(),
            "  \t\nこんにちは🚀  "
        );
    }

    #[test]
    fn error_path_missing_field() {
        let m: Map<String, Value> = Map::new();
        let err = str_field(&m, "missing", 7).unwrap_err();
        assert_eq!(err, "line 7: missing required field \"missing\"");
    }

    #[test]
    fn error_path_wrong_type() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(123.into()));
        let err = str_field(&m, "num", 13).unwrap_err();
        assert_eq!(err, "line 13: missing required field \"num\"");
    }

    #[test]
    fn adversarial_null_value() {
        let mut m = Map::new();
        m.insert("null".to_string(), Value::Null);
        let err = str_field(&m, "null", 5).unwrap_err();
        assert_eq!(err, "line 5: missing required field \"null\"");
    }
}
```
