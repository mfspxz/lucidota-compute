# Burn execution exec-78c0480c2e35

- ts: 2026-10-08T20:09:01Z
- lane: nvidia
- task_id: task-9b92776a7b66
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for strf in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 748ba758a0f2657e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19421
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-78c0480c2e35"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-78c0480c2e35.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_strf {
    use super::strf;
    use serde_json::{Map, Value};

    #[test]
    fn strf_happy_present_string() {
        let mut m: Map<String, Value> = Map::new();
        m.insert("key".to_string(), Value::String("value".to_string()));
        assert_eq!(strf(&m, "key"), "value");
    }

    fn strf_happy_missing_key() {
        let m: Map<String, Value> = Map::new();
        assert_eq!(strf(&m, "absent"), "");
    }

    #[test]
    fn strf_happy_empty_string_value() {
        let mut m: Map<String, Value> = Map::new();
        m.insert("key".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "key"), "");
    }

    #[test]
    fn strf_error_non_string_value() {
        let mut m: Map<String, Value> = Map::new();
        m.insert("num".to_string(), Value::Number(42.into()));
        m.insert("bool".to_string(), Value::Bool(true));
        m.insert("arr".to_string(), Value::Array(vec![]));
        m.insert("obj".to_string(), Value::Object(Map::new()));
        assert_eq!(strf(&m, "num"), "");
        assert_eq!(strf(&m, "bool"), "");
        assert_eq!(strf(&m, "arr"), "");
        assert_eq!(strf(&m, "obj"), "");
    }

    #[test]
    fn strf_error_null_value() {
        let mut m: Map<String, Value> = Map::new();
        m.insert("null".to_string(), Value::Null);
        assert_eq!(strf(&m, "null"), "");
    }

    #[test]
    fn strf_adversarial_long_key_and_value() {
        let long_key = "k".repeat(10_000);
        let long_val = "v".repeat(10_000);
        let mut m: Map<String, Value> = Map::new();
        m.insert(long_key.clone(), Value::String(long_val.clone()));
        assert_eq!(strf(&m, &long_key), long_val);
        // hostile caller supplies a key that does not exist but is huge
        let fake_key = "x".repeat(10_000);
        assert_eq!(strf(&m, &fake_key), "");
    }
}
```
