# Burn execution exec-e50cd2a50247

- ts: 2026-10-08T20:34:01Z
- lane: nvidia
- task_id: task-88599656e005
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for kv in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f2840e3d8e0a8a4b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21583
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e50cd2a50247"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e50cd2a50247.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_kv {
    use super::kv;
    use std::collections::BTreeMap;

    #[test]
    fn test_kv_empty_input() {
        let args: Vec<String> = vec![];
        let map = kv(&args);
        let expected: BTreeMap<String, String> = BTreeMap::new();
        assert_eq!(map, expected);
    }

    #[test]
    fn test_kv_single_pair() {
        let args = vec!["foo=bar".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("foo".to_string(), "bar".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn test_kv_duplicate_keys_last_wins() {
        let args = vec!["a=1".to_string(), "a=2".to_string(), "b=3".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("a".to_string(), "2".to_string());
        expected.insert("b".to_string(), "3".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn test_kv_ignores_malformed_entries() {
        let args = vec!["foo".to_string(), "bar=baz".to_string(), "no_eq".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("bar".to_string(), "baz".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn test_kv_empty_key_or_value_handled() {
        let args = vec!["=value".to_string(), "key=".to_string(), "==".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("".to_string(), "".to_string()); // last "==" wins
        expected.insert("key".to_string(), "".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn test_kv_adversarial_long_unicode() {
        let long_key = "🚀".repeat(1000);
        let long_val = "🌟".repeat(2000);
        let args = vec![
            format!("{}={}", long_key, long_val),
            "normal=value".to_string(),
        ];
        let map = kv(&args);
        assert_eq!(map.get("normal"), Some(&"value".to_string()));
        assert_eq!(map.get(&long_key), Some(&long_val));
        assert_eq!(map.len(), 2);
    }
}
```
