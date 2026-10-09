# Burn execution exec-0caa4a5db1fb

- ts: 2026-10-08T20:53:11Z
- lane: nvidia
- task_id: task-bfd27d2d1907
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for strf in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5e2b7d6b95520a2c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13879
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0caa4a5db1fb"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0caa4a5db1fb.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_strf {
    use super::strf;
    use serde_json::{Value, Map};

    #[test]
    fn happy_string_present() {
        let mut m = Map::new();
        m.insert("key".to_string(), Value::String("value".to_string()));
        assert_eq!(strf(&m, "key"), "value");
    }

    #[test]
    fn happy_empty_string() {
        let mut m = Map::new();
        m.insert("key".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "key"), "");
    }

    #[test]
    fn boundary_missing_key() {
        let m = Map::new();
        assert_eq!(strf(&m, "missing"), "");
    }

    #[test]
    fn error_non_string_number() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(42.into()));
        assert_eq!(strf(&m, "num"), "");
    }

    #[test]
    fn error_non_string_object() {
        let mut m = Map::new();
        m.insert("obj".to_string(), Value::Object(Map::new()));
        assert_eq!(strf(&m, "obj"), "");
    }

    #[test]
    fn adversarial_large_string() {
        let big = "x".repeat(1_000_000);
        let mut m = Map::new();
        m.insert("big".to_string(), Value::String(big.clone()));
        assert_eq!(strf(&m, "big"), big);
    }
}
```
