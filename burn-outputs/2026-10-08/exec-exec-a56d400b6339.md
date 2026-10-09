# Burn execution exec-a56d400b6339

- ts: 2026-10-08T20:35:01Z
- lane: nvidia
- task_id: task-6a5b1e864d89
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for strf in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ab2c024a2cb501b6
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 10722
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a56d400b6339"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a56d400b6339.txt

## Output excerpt

Internal reasoning: outline test cases for strf: happy path (string present, empty string), boundary (missing key), error (non-string, null), adversarial (very long key, weird Unicode). Use serde_json types. Ensure each test uses assert_eq/assert!.

Now produce the test module code.

```rust
#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::{Value, Map};

    #[test]
    fn strf_returns_some_when_string_present() {
        let mut m = Map::new();
        m.insert("foo".to_string(), Value::String("bar".to_string()));
        assert_eq!(strf(&m, "foo"), Some("bar".to_string()));
    }

    #[test]
    fn strf_returns_some_for_empty_string() {
        let mut m = Map::new();
        m.insert("empty".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "empty"), Some("".to_string()));
    }

    #[test]
    fn strf_returns_none_when_key_missing() {
        let m: Map<String, Value> = Map::new();
        assert_eq!(strf(&m, "missing"), None);
    }

    #[test]
    fn strf_returns_none_for_non_string_value() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(42.into()));
        assert_eq!(strf(&m, "num"), None);
    }

    #[test]
    fn strf_returns_none_for_null_value() {
        let mut m = Map::new();
        m.insert("null".to_string(), Value::Null);
        assert_eq!(strf(&m, "null"), None);
    }

    #[test]
    fn strf_handles_adversarial_key() {
        // Very long key and Unicode including surrogate-like code points (valid UTF-8)
        let long_key = "🦀".repeat(10_000);
        let mut m = Map::new();
        m.insert(long_key.clone(), Value::String("value".to_string()));
        assert_eq!(strf(&m, &long_key), Some("value".to_string()));
        // Ensure lookup with a non‑existent similarly long key returns None
        let fake_key = "🦀".repeat(9_999) + "X";
        assert_eq!(strf(&m, &fake_key), None);
    }
}
```
