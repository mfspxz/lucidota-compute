# Burn execution exec-f7c257103f4a

- ts: 2026-10-08T20:07:00Z
- lane: nvidia
- task_id: task-5e6f849d499f
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for strf in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7ce7f5da615bcdf6
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13346
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f7c257103f4a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f7c257103f4a.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn strf_returns_some_when_key_present_string() {
        let mut m: Map<String, Value> = Map::new();
        m.insert("k".to_string(), Value::String("value".to_string()));
        assert_eq!(strf(&m, "k"), Some("value".to_string()));
    }

    #[test]
    fn strf_returns_some_empty_string() {
        let mut m: Map<String, Value> = Map::new();
        m.insert("k".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "k"), Some("".to_string()));
    }

    #[test]
    fn strf_returns_none_when_key_missing() {
        let m: Map<String, Value> = Map::new();
        assert_eq!(strf(&m, "missing"), None);
    }

    #[test]
    fn strf_returns_none_when_value_is_not_string() {
        let mut m: Map<String, Value> = Map::new();
        m.insert("k".to_string(), Value::Number(42.into()));
        assert_eq!(strf(&m, "k"), None);
    }

    #[test]
    fn strf_handles_unicode_key() {
        let mut m: Map<String, Value> = Map::new();
        let key = "😀🚀✨";
        m.insert(key.to_string(), Value::String("unicode".to_string()));
        assert_eq!(strf(&m, key), Some("unicode".to_string()));
    }

    #[test]
    fn strf_resists_very_long_key() {
        let long_key = "a".repeat(10_000);
        let mut m: Map<String, Value> = Map::new();
        m.insert(long_key.clone(), Value::String("ok".to_string()));
        assert_eq!(strf(&m, &long_key), Some("ok".to_string()));
    }
}
```
