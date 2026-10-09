# Burn execution exec-72868a48f35e

- ts: 2026-10-08T20:12:27Z
- lane: nvidia
- task_id: task-f531db0a03ab
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for str_field in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: bfadf59d4bc247c2
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11700
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-72868a48f35e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-72868a48f35e.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_str_field {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn test_happy_path_normal_string() {
        let mut m = Map::new();
        m.insert("name".to_string(), Value::String("Alice".to_string()));
        assert_eq!(str_field(&m, "name", 10), Ok("Alice".to_string()));
    }

    #[test]
    fn test_happy_path_empty_string() {
        let mut m = Map::new();
        m.insert("empty".to_string(), Value::String("".to_string()));
        assert_eq!(str_field(&m, "empty", 5), Ok("".to_string()));
    }

    #[test]
    fn test_happy_path_unicode_and_whitespace() {
        let mut m = Map::new();
        m.insert("utf".to_string(), Value::String("  🚀 🌟  ".to_string()));
        assert_eq!(str_field(&m, "utf", 1), Ok("  🚀 🌟  ".to_string()));
    }

    #[test]
    fn test_error_missing_field() {
        let m = Map::new();
        assert_eq!(
            str_field(&m, "missing", 42),
            Err("line 42: missing required field \"missing\"".to_string())
        );
    }

    #[test]
    fn test_error_wrong_type_number() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(123.into()));
        assert_eq!(
            str_field(&m, "num", 7),
            Err("line 7: missing required field \"num\"".to_string())
        );
    }

    #[test]
    fn test_adversarial_null_and_object() {
        let mut m = Map::new();
        m.insert("bad".to_string(), Value::Null);
        assert_eq!(
            str_field(&m, "bad", 3),
            Err("line 3: missing required field \"bad\"".to_string())
        );
        m.insert("bad2".to_string(), Value::Object(Map::new()));
        assert_eq!(
            str_field(&m, "bad2", 9),
            Err("line 9: missing required field \"bad2\"".to_string())
        );
        m.insert("bad3".to_string(), Value::Array(vec![]));
        assert_eq!(
            str_field(&m, "bad3", 15),
            Err("line 15: missing required field \"bad3\"".to_string())
        );
    }
}
```
