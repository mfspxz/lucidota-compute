# Burn execution exec-56c306dc0a28

- ts: 2026-10-08T20:21:00Z
- lane: nvidia
- task_id: task-174c4057cdbc
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for strf in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: beb893126e89fbf7
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21008
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-56c306dc0a28"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-56c306dc0a28.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn happy_path_string_present() {
        let mut m = Map::new();
        m.insert("key".to_string(), Value::String("expected".to_string()));
        assert_eq!(strf(&m, "key"), "expected");
    }

    #[test]
    fn boundary_path_empty_string() {
        let mut m = Map::new();
        m.insert("key".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "key"), "");
    }

    #[test]
    fn boundary_path_missing_key() {
        let mut m = Map::new();
        m.insert("other".to_string(), Value::String("value".to_string()));
        assert_eq!(strf(&m, "missing"), "");
    }

    #[test]
    fn error_path_non_string_number() {
        let mut m = Map::new();
        m.insert("key".to_string(), Value::Number(42.into()));
        assert_eq!(strf(&m, "key"), "");
    }

    #[test]
    fn error_path_non_string_bool() {
        let mut m = Map::new();
        m.insert("key".to_string(), Value::Bool(true));
        assert_eq!(strf(&m, "key"), "");
    }

    #[test]
    fn adversarial_path_unicode_and_long() {
        let mut m = Map::new();
        let key = "🚀🌟ключ";
        let value = "😀🎉".to_string() + &"a".repeat(9_970);
        m.insert(key.to_string(), Value::String(value.clone()));
        assert_eq!(strf(&m, key), value);
    }
}
```
