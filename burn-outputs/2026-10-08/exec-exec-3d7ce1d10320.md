# Burn execution exec-3d7ce1d10320

- ts: 2026-10-08T20:15:45Z
- lane: nvidia
- task_id: task-b94c0ca46568
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for str_field in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6b285914468104ac
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16978
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3d7ce1d10320"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3d7ce1d10320.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_str_field {
    use super::*;
    use serde_json::{Value, Map};

    #[test]
    fn happy_path_simple() {
        let mut m = Map::new();
        m.insert("name".to_string(), Value::String("Alice".to_string()));
        assert_eq!(str_field(&m, "name", 10).unwrap(), "Alice");
    }

    #[test]
    fn happy_path_empty_string() {
        let mut m = Map::new();
        m.insert("empty".to_string(), Value::String("".to_string()));
        assert_eq!(str_field(&m, "empty", 5).unwrap(), "");
    }

    #[test]
    fn happy_path_unicode_and_whitespace() {
        let mut m = Map::new();
        m.insert(
            "unicode".to_string(),
            Value::String("  🚀 こんにちは\n\t".to_string()),
        );
        assert_eq!(
            str_field(&m, "unicode", 1).unwrap(),
            "  🚀 こんにちは\n\t"
        );
    }

    #[test]
    fn error_missing_key() {
        let m: Map<String, Value> = Map::new();
        let err = str_field(&m, "missing", 42).unwrap_err();
        assert_eq!(err, "line 42: missing required field \"missing\"");
    }

    #[test]
    fn error_wrong_type() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(123.into()));
        let err = str_field(&m, "num", 7).unwrap_err();
        assert_eq!(err, "line 7: missing required field \"num\"");
    }

    #[test]
    fn adversarial_key_with_control_chars_and_long() {
        let long_key = "A".repeat(10_000);
        let mut m = Map::new();
        m.insert(long_key.clone(), Value::String("value".to_string()));
        assert_eq!(str_field(&m, &long_key, 1).unwrap(), "value");

        let wrong_key = long_key + "X";
        let err = str_field(&m, &wrong_key, 2).unwrap_err();
        assert_eq!(
            err,
            format!("line 2: missing required field \"{}\"", wrong_key)
        );
    }
}
```
