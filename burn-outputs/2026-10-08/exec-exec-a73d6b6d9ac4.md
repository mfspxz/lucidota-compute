# Burn execution exec-a73d6b6d9ac4

- ts: 2026-10-08T20:48:08Z
- lane: nvidia
- task_id: task-1cffe5986cd0
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for strf in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: df391774eed20afc
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21093
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a73d6b6d9ac4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a73d6b6d9ac4.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_strf {
    use super::strf;
    use serde_json::{Map, Value};

    #[test]
    fn test_strf_happy_path_exists() {
        let mut m = Map::new();
        m.insert("foo".to_string(), Value::String("bar".to_string()));
        assert_eq!(strf(&m, "foo"), Some("bar".to_string()));
    }

    #[test]
    fn test_strf_happy_path_empty_string() {
        let mut m = Map::new();
        m.insert("empty".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "empty"), Some("".to_string()));
    }

    #[test]
    fn test_strf_boundary_missing_key() {
        let mut m = Map::new();
        m.insert("other".to_string(), Value::String("value".to_string()));
        assert_eq!(strf(&m, "missing"), None);
    }

    #[test]
    fn test_strf_error_path_non_string() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(42.into()));
        assert_eq!(strf(&m, "num"), None);
    }

    #[test]
    fn test_strf_error_path_null() {
        let mut m = Map::new();
        m.insert("null".to_string(), Value::Null);
        assert_eq!(strf(&m, "null"), None);
    }

    #[test]
    fn test_strf_adversarial_unicode_and_null_bytes() {
        let s = "😀\0rust".to_string();
        let mut m = Map::new();
        m.insert("weird".to_string(), Value::String(s.clone()));
        assert_eq!(strf(&m, "weird"), Some(s));
    }
}
```
