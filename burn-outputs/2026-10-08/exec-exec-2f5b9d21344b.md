# Burn execution exec-2f5b9d21344b

- ts: 2026-10-08T20:56:35Z
- lane: nvidia
- task_id: task-bbac295285aa
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for strf in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a322d3306a1c1c63
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11392
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2f5b9d21344b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2f5b9d21344b.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::{json, Map, Value};

    #[test]
    fn test_strf_happy_path() {
        let mut m = Map::new();
        m.insert("key".to_string(), Value::String("value".to_string()));
        assert_eq!(strf(&m, "key"), "value");
    }

    #[test]
    fn test_strf_missing_key() {
        let m: Map<String, Value> = Map::new();
        assert_eq!(strf(&m, "missing"), "");
    }

    #[test]
    fn test_strf_non_string_value() {
        let mut m = Map::new();
        m.insert("num".to_string(), json!(42));
        assert_eq!(strf(&m, "num"), "");
    }

    #[test]
    fn test_strf_empty_string_value() {
        let mut m = Map::new();
        m.insert("empty".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "empty"), "");
    }

    #[test]
    fn test_strf_whitespace_only() {
        let mut m = Map::new();
        m.insert("ws".to_string(), Value::String("   \t\n".to_string()));
        assert_eq!(strf(&m, "ws"), "   \t\n");
    }

    #[test]
    fn test_strf_adversarial_hostile_caller() {
        let mut m = Map::new();
        let long_key = "x".repeat(10_000);
        m.insert(long_key.clone(), Value::String("deep".to_string()));
        assert_eq!(strf(&m, &long_key), "deep");
        let fake_key = "x".repeat(9_999) + "y";
        assert_eq!(strf(&m, &fake_key), "");
    }
}
```
