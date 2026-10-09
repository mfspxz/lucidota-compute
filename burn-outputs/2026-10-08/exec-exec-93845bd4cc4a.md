# Burn execution exec-93845bd4cc4a

- ts: 2026-10-08T20:47:02Z
- lane: nvidia
- task_id: task-dc6bb7ead6bd
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for strf in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f2e7ed6fd71e7cb0
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25728
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-93845bd4cc4a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-93845bd4cc4a.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::{Value, Map};

    #[test]
    fn test_strf_returns_string_when_present() {
        let mut m = Map::new();
        m.insert("foo".to_string(), Value::String("bar".to_string()));
        assert_eq!(strf(&m, "foo"), "bar");
    }

    #[test]
    fn test_strf_returns_empty_when_key_missing() {
        let m: Map<String, Value> = Map::new();
        assert_eq!(strf(&m, "missing"), "");
    }

    #[test]
    fn test_strf_boundary_empty_string_value() {
        let mut m = Map::new();
        m.insert("foo".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "foo"), "");
    }

    #[test]
    fn test_strf_returns_empty_when_value_is_number() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(42.into()));
        assert_eq!(strf(&m, "num"), "");
    }

    #[test]
    fn test_strf_returns_empty_when_value_is_object() {
        let mut m = Map::new();
        m.insert("obj".to_string(), Value::Object(Map::new()));
        assert_eq!(strf(&m, "obj"), "");
    }

    #[test]
    fn test_strf_adversarial_long_key_and_deep_nested_value() {
        let long_key: String = std::iter::repeat('a').take(10_000).collect();
        // Deeply nested array: [[[...]]] 5 levels deep, innermost empty
        let nested = Value::Array(vec![
            Value::Array(vec![
                Value::Array(vec![
                    Value::Array(vec![
                        Value::Array(vec![]),
                    ]),
                ]),
            ]),
        ]);
        let mut m = Map::new();
        m.insert(long_key.clone(), nested);
        // Key exists but value is not a string → should return empty string
        assert_eq!(strf(&m, &long_key), "");
        // Non‑existent key also returns empty
        assert_eq!(strf(&m, "does_not_exist"), "");
    }
}
```
