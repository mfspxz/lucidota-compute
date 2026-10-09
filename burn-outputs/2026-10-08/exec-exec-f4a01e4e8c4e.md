# Burn execution exec-f4a01e4e8c4e

- ts: 2026-10-08T20:40:55Z
- lane: nvidia
- task_id: task-93cc9f698d3b
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for strf in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: df42f060ab8f6890
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 45855
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f4a01e4e8c4e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f4a01e4e8c4e.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn happy_path_normal_string() {
        let mut m = Map::new();
        m.insert("name".to_string(), Value::String("Alice".to_string()));
        assert_eq!(strf(&m, "name"), "Alice");
    }

    #[test]
    fn happy_path_empty_string_value() {
        let mut m = Map::new();
        m.insert("empty".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "empty"), "");
    }

    #[test]
    fn happy_path_unicode_and_whitespace() {
        let mut m = Map::new();
        m.insert("unicode".to_string(), Value::String("😀 你好\n\t".to_string()));
        assert_eq!(strf(&m, "unicode"), "😀 你好\n\t");
    }

    #[test]
    fn error_path_missing_key() {
        let m = Map::new();
        assert_eq!(strf(&m, "missing"), "");
    }

    #[test]
    fn error_path_non_string_value() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(42.into()));
        m.insert("bool".to_string(), Value::Bool(true));
        m.insert("arr".to_string(), Value::Array(vec![]));
        m.insert("obj".to_string(), Value::Object(Map::new()));
        m.insert("null".to_string(), Value::Null);
        assert_eq!(strf(&m, "num"), "");
        assert_eq!(strf(&m, "bool"), "");
        assert_eq!(strf(&m, "arr"), "");
        assert_eq!(strf(&m, "obj"), "");
        assert_eq!(strf(&m, "null"), "");
    }

    #[test]
    fn adversarial_empty_key_and_long_input() {
        // empty key
        let mut m = Map::new();
        m.insert("".to_string(), Value::String("value_for_empty_key".to_string()));
        assert_eq!(strf(&m, ""), "value_for_empty_key");

        // very long string value
        let long = "x".repeat(10_000);
        let mut m2 = Map::new();
        m2.insert("long".to_string(), Value::String(long.clone()));
        assert_eq!(strf(&m2, "long"), long);
    }
}
```
