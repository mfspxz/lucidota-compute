# Burn execution exec-8c6e7f1a693c

- ts: 2026-10-08T20:12:15Z
- lane: nvidia
- task_id: task-782bc946849f
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for kv in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c7b3b9ac0f7fac40
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17577
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8c6e7f1a693c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8c6e7f1a693c.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_kv {
    use super::*;
    use std::collections::BTreeMap;

    #[test]
    fn test_kv_empty_args() {
        let args: Vec<String> = Vec::new();
        let map = kv(&args);
        assert!(map.is_empty());
    }

    #[test]
    fn test_kv_single_pair() {
        let args = vec!("foo=bar".to_string());
        let mut expected = BTreeMap::new();
        expected.insert("foo".to_string(), "bar".to_string());
        assert_eq!(kv(&args), expected);
    }

    #[test]
    fn test_kv_multiple_pairs() {
        let args = vec!(
            "a=1".to_string(),
            "b=2".to_string(),
            "c=3".to_string()
        );
        let mut expected = BTreeMap::new();
        expected.insert("a".to_string(), "1".to_string());
        expected.insert("b".to_string(), "2".to_string());
        expected.insert("c".to_string(), "3".to_string());
        assert_eq!(kv(&args), expected);
    }

    #[test]
    fn test_kv_ignore_malformed() {
        let args = vec!(
            "good=value".to_string(),
            "novalue".to_string(),
            "another=thing".to_string(),
            "=".to_string(), // yields key="", value=""
            "weird=".to_string()
        );
        let mut expected = BTreeMap::new();
        expected.insert("good".to_string(), "value".to_string());
        expected.insert("another".to_string(), "thing".to_string());
        expected.insert("".to_string(), "".to_string()); // from "="
        expected.insert("weird".to_string(), "".to_string()); // from "weird="
        assert_eq!(kv(&args), expected);
    }

    #[test]
    fn test_kv_duplicate_keys() {
        let args = vec!(
            "x=first".to_string(),
            "y=second".to_string(),
            "x=third".to_string()
        );
        let mut expected = BTreeMap::new();
        expected.insert("x".to_string(), "third".to_string()); // last wins
        expected.insert("y".to_string(), "second".to_string());
        assert_eq!(kv(&args), expected);
    }

    #[test]
    fn test_kv_adversarial_input() {
        // Very long key and value, Unicode, multiple equals, embedded nulls
        let long_key = "🔑".repeat(1000);
        let long_value = "💎".repeat(2000);
        let args = vec!(
            format!("{}={}", long_key, long_value),
            "a==b==c".to_string(), // split_once yields key="a", value "b==c"
            "\0nullkey\0=\0nullval\0".to_string(),
            "".to_string(), // empty string yields no '=', ignored
            "=".to_string() // key="", value=""
        );
        let mut expected = BTreeMap::new();
        expected.insert(long_key, long_value);
        expected.insert("a".to_string(), "b==c".to_string());
        expected.insert("\0nullkey\0".to_string(), "\0nullval\0".to_string());
        expected.insert("".to_string(), "".to_string());
        assert_eq!(kv(&args), expected);
    }
}
```
