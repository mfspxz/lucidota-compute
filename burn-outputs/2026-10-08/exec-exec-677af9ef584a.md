# Burn execution exec-677af9ef584a

- ts: 2026-10-08T20:59:47Z
- lane: nvidia
- task_id: task-f535c76ad33f
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for strf in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8b1b8ebebef3a8cb
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16456
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-677af9ef584a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-677af9ef584a.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_strf {
    use super::strf;
    use serde_json::{Map, Value};

    #[test]
    fn happy_path_basic() {
        let mut m = Map::new();
        m.insert("key".to_string(), Value::String("value".to_string()));
        assert_eq!(strf(&m, "key"), "value");
    }

    #[test]
    fn happy_path_boundary_empty_string() {
        let mut m = Map::new();
        m.insert("key".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "key"), "");
    }

    #[test]
    fn happy_path_non_string_returns_empty() {
        let mut m = Map::new();
        m.insert("key".to_string(), Value::Number(42.into()));
        assert_eq!(strf(&m, "key"), "");
    }

    #[test]
    fn error_path_missing_key() {
        let m = Map::new();
        assert_eq!(strf(&m, "missing"), "");
    }

    #[test]
    fn error_path_null_value() {
        let mut m = Map::new();
        m.insert("key".to_string(), Value::Null);
        assert_eq!(strf(&m, "key"), "");
    }

    #[test]
    fn adversarial_large_input() {
        let big = "a".repeat(10_000);
        let mut m = Map::new();
        m.insert("key".to_string(), Value::String(big.clone()));
        assert_eq!(strf(&m, "key"), big);
    }
}
```
