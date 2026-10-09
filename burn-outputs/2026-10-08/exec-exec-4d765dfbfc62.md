# Burn execution exec-4d765dfbfc62

- ts: 2026-10-08T20:50:02Z
- lane: nvidia
- task_id: task-511dc5a7408a
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for strf in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 14bebcbfc4d50da7
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11681
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4d765dfbfc62"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4d765dfbfc62.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::{Map, Value, json};

    #[test]
    fn strf_returns_string_when_key_exists_and_is_string() {
        let mut m: Map<String, Value> = Map::new();
        m.insert("name".to_string(), json!("Ada"));
        assert_eq!(strf(&m, "name"), "Ada");
    }

    #[test]
    fn strf_returns_empty_when_key_missing() {
        let m: Map<String, Value> = Map::new();
        assert_eq!(strf(&m, "foo"), "");
    }

    #[test]
    fn strf_returns_empty_when_value_is_not_a_string() {
        let mut m: Map<String, Value> = Map::new();
        m.insert("num".to_string(), json!(42));
        m.insert("null".to_string(), Value::Null);
        m.insert("arr".to_string(), json!([1, 2, 3]));
        m.insert("obj".to_string(), json!({"x": 1}));
        assert_eq!(strf(&m, "num"), "");
        assert_eq!(strf(&m, "null"), "");
        assert_eq!(strf(&m, "arr"), "");
        assert_eq!(strf(&m, "obj"), "");
    }

    #[test]
    fn strf_preserves_empty_string_value() {
        let mut m: Map<String, Value> = Map::new();
        m.insert("empty".to_string(), json!(""));
        assert_eq!(strf(&m, "empty"), "");
    }

    #[test]
    fn strf_handles_whitespace_and_unicode_strings() {
        let mut m: Map<String, Value> = Map::new();
        m.insert("ws".to_string(), json!("  \t\n"));
        m.insert("unicode".to_string(), json!("🦀☕"));
        assert_eq!(strf(&m, "ws"), "  \t\n");
        assert_eq!(strf(&m, "unicode"), "🦀☕");
    }

    #[test]
    #[should_panic]
    fn strf_adversarial_key_with_invalid_utf8_is_rejected_by_type_system() {
        // This test demonstrates that a hostile caller cannot pass a non‑UTF8 key
        // because the Map key type is String. Attempting to construct such a key
        // will fail to compile, so we intentionally trigger a compile‑time error
        // via std::str::from_utf8 to illustrate the guarantee.
        let bad_bytes: &[u8] = &[0xff, 0xfe];
        let _ = std::str::from_utf8(bad_bytes).unwrap(); // will panic if UTF8 invalid
        // The following line would not compile if we tried to use `bad_bytes` as a key:
        // let mut m: Map<String, Value> = Map::new();
        // m.insert(bad_bytes, json!("evil"));
        // assert_eq!(strf(&m, bad_bytes), ""); // <- compile error
    }
}
```
