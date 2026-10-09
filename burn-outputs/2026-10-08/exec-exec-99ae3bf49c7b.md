# Burn execution exec-99ae3bf49c7b

- ts: 2026-10-08T20:26:25Z
- lane: nvidia
- task_id: task-a9b78c9d26b0
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for kv in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b348153e91c3e797
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21771
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-99ae3bf49c7b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-99ae3bf49c7b.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_kv {
    use super::*;
    use std::collections::BTreeMap;

    #[test]
    fn test_kv_empty_input() {
        let args: Vec<String> = vec![];
        let map = kv(&args);
        assert!(map.is_empty());
    }

    #[test]
    fn test_kv_simple_pair() {
        let args = vec!["key=value".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("key".to_string(), "value".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn test_kv_multiple_pairs() {
        let args = vec![
            "a=1".to_string(),
            "b=2".to_string(),
            "c=3".to_string(),
        ];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("a".to_string(), "1".to_string());
        expected.insert("b".to_string(), "2".to_string());
        expected.insert("c".to_string(), "3".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn test_kv_ignores_malformed() {
        let args = vec![
            "foo".to_string(),
            "bar=baz".to_string(),
            "qux".to_string(),
        ];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("bar".to_string(), "baz".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn test_kv_duplicate_key_overwrites() {
        let args = vec![
            "id=first".to_string(),
            "id=second".to_string(),
            "other=value".to_string(),
        ];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("id".to_string(), "second".to_string());
        expected.insert("other".to_string(), "value".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn test_kv_adversarial_input() {
        let long_key = "x".repeat(10_000);
        let long_val = "y".repeat(10_000);
        let args = vec![
            "=novalue".to_string(),
            "empty=".to_string(),
            "a=b=c=d".to_string(),
            format!("{}={}", long_key, long_val),
            "🦀=rust".to_string(),
            "key=🚀".to_string(),
        ];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("".to_string(), "novalue".to_string());
        expected.insert("empty".to_string(), "".to_string());
        expected.insert("a".to_string(), "b=c=d".to_string());
        expected.insert(long_key, long_val);
        expected.insert("🦀".to_string(), "rust".to_string());
        expected.insert("key".to_string(), "🚀".to_string());
        assert_eq!(map, expected);
    }
}
```
