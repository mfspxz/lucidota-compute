# Burn execution exec-d7dcee8aa798

- ts: 2026-10-08T20:44:47Z
- lane: nvidia
- task_id: task-9a6994c3579e
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for strf in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2a35fe6ca792fce1
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14350
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d7dcee8aa798"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d7dcee8aa798.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn strf_returns_some_when_string_present() {
        let mut m = Map::new();
        m.insert("k".to_string(), Value::String("hello".to_string()));
        assert_eq!(strf(&m, "k"), Some("hello".to_string()));
    }

    #[test]
    fn strf_returns_some_for_empty_string() {
        let mut m = Map::new();
        m.insert("k".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "k"), Some("".to_string()));
    }

    #[test]
    fn strf_returns_none_when_key_missing() {
        let m: Map<String, Value> = Map::new();
        assert_eq!(strf(&m, "missing"), None);
    }

    #[test]
    fn strf_returns_none_when_value_is_not_a_string() {
        let mut m = Map::new();
        m.insert("k".to_string(), Value::Number(42.into()));
        assert_eq!(strf(&m, "k"), None);
    }

    #[test]
    fn strf_returns_none_when_value_is_null() {
        let mut m = Map::new();
        m.insert("k".to_string(), Value::Null);
        assert_eq!(strf(&m, "k"), None);
    }

    #[test]
    fn strf_does_not_panic_on_adversarial_input() {
        // Very long key, weird Unicode, and a non‑string value
        let mut m = Map::new();
        let long_key = "🦀".repeat(10_000);
        m.insert(long_key.clone(), Value::Bool(true));
        // Should not panic and must return None
        assert_eq!(strf(&m, &long_key), None);
        // Also test with a key that contains interior nul bytes (as UTF‑8 it's valid)
        let weird_key = "k\0x00ey".to_string();
        m.insert(weird_key.clone(), Value::Array(vec![]));
        assert_eq!(strf(&m, &weird_key), None);
    }
}
```
