# Burn execution exec-7258c2cd5335

- ts: 2026-10-08T20:15:24Z
- lane: nvidia
- task_id: task-4383c298e468
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for kv in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2744840036a44709
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13961
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-7258c2cd5335"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7258c2cd5335.txt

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
        assert!(map.is_empty());
    }

    #[test]
    fn test_kv_single_pair() {
        let args = vec!["key=value".to_string()];
        let map = kv(&args);
        assert_eq!(map.len(), 1);
        assert_eq!(map.get("key"), Some(&"value".to_string()));
    }

    #[test]
    fn test_kv_multiple_pairs_with_extra_equals() {
        let args = vec![
            "a=b=c".to_string(),
            "d=".to_string(),
            "=e".to_string(),
            "f==g".to_string(),
        ];
        let map = kv(&args);
        assert_eq!(map.get("a"), Some(&"b=c".to_string()));
        assert_eq!(map.get("d"), Some(&"".to_string()));
        assert_eq!(map.get(""), Some(&"e".to_string()));
        assert_eq!(map.get("f"), Some(&"=g".to_string()));
        assert_eq!(map.len(), 4);
    }

    #[test]
    fn test_kv_long_key_and_value() {
        let key = "x".repeat(10_000);
        let val = "y".repeat(10_000);
        let args = vec![format!("{}={}", key, val)];
        let map = kv(&args);
        assert_eq!(map.get(&key), Some(&val));
        assert_eq!(map.len(), 1);
    }

    #[test]
    fn test_kv_ignores_non_kv_args() {
        let args = vec![
            "noglue".to_string(),
            "also_no_eq".to_string(),
            "".to_string(),
            "=".to_string(),
        ];
        let map = kv(&args);
        // Only the lone "=" yields an entry with empty key and empty value
        assert_eq!(map.len(), 1);
        assert_eq!(map.get(""), Some(&"".to_string()));
    }

    #[test]
    #[should_panic = false] // adversarial: ensure no panic on weird input
    fn test_kv_adversarial_input() {
        // Embed many '=' and Unicode to stress splitting logic
        let args = vec![
            "🚀=🌟=💥".to_string(),
            "⚡️==".to_string(),
            "＝＝".to_string(), // fullwidth equals, not recognized as '=', so ignored
            "normal=value".to_string(),
            "=".repeat(100).to_string(),
        ];
        let map = kv(&args);
        assert_eq!(map.get("🚀"), Some(&"🌟=💥".to_string()));
        assert_eq!(map.get("⚡️"), Some(&"".to_string()));
        assert_eq!(map.get("normal"), Some(&"value".to_string()));
        // The string of many '=' yields key empty, value many '=' minus first
        let many_eq = "=".repeat(99);
        assert_eq!(map.get(""), Some(&many_eq));
        // No panic should have occurred; map length reflects successful inserts
        assert_eq!(map.len(), 4);
    }
}
```
