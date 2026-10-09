# Burn execution exec-7bcadeedccf5

- ts: 2026-10-08T20:13:17Z
- lane: nvidia
- task_id: task-ad0609fe5496
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for strf in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5192ff8416449c8d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17549
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-7bcadeedccf5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7bcadeedccf5.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_strf {
    use super::strf;
    use serde_json::{Value, json};
    use std::collections::HashMap;

    type Map = HashMap<String, Value>;

    #[test]
    fn happy_path_key_present_string() {
        let mut m = Map::new();
        m.insert("foo".to_string(), json!("bar"));
        assert_eq!(strf(&m, "foo"), "bar");
    }

    #[test]
    fn happy_path_key_missing_returns_empty() {
        let m = Map::new();
        assert_eq!(strf(&m, "missing"), "");
    }

    #[test]
    fn happy_path_key_present_non_string_returns_empty() {
        let mut m = Map::new();
        m.insert("num".to_string(), json!(42));
        assert_eq!(strf(&m, "num"), "");
    }

    #[test]
    fn error_path_value_is_null() {
        let mut m = Map::new();
        m.insert("null".to_string(), Value::Null);
        assert_eq!(strf(&m, "null"), "");
    }

    #[test]
    fn error_path_value_is_array_or_object() {
        let mut m = Map::new();
        m.insert("arr".to_string(), json!([1, 2, 3]));
        assert_eq!(strf(&m, "arr"), "");

        let mut m2 = Map::new();
        m2.insert("obj".to_string(), json!({ "a": 1 }));
        assert_eq!(strf(&m2, "obj"), "");
    }

    #[test]
    fn adversarial_very_long_string_value() {
        let long = "x".repeat(1_000_000);
        let mut m = Map::new();
        m.insert("big".to_string(), json!(long));
        assert_eq!(strf(&m, "big"), long);
    }
}
```
