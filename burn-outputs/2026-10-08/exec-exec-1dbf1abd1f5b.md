# Burn execution exec-1dbf1abd1f5b

- ts: 2026-10-08T20:46:53Z
- lane: nvidia
- task_id: task-629016e7dbd2
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for kv in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4e14d6b31f9fd914
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17787
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1dbf1abd1f5b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1dbf1abd1f5b.txt

## Output excerpt

#[cfg(test)]
mod tests_kv {
    use super::kv;
    use std::collections::BTreeMap;

    #[test]
    fn test_kv_empty_input() {
        let args: Vec<String> = Vec::new();
        let map = kv(&args);
        assert!(map.is_empty());
    }

    #[test]
    fn test_kv_single_pair() {
        let args = vec!["key=value".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("key".to_string(), "value".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn test_kv_multiple_pairs_and_duplicates() {
        let args = vec![
            "a=1".to_string(),
            "b=2".to_string(),
            "a=3".to_string(),
            "c=".to_string(),
            "=d".to_string(),
        ];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("a".to_string(), "3".to_string());
        expected.insert("b".to_string(), "2".to_string());
        expected.insert("c".to_string(), "".to_string());
        expected.insert("".to_string(), "d".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn test_kv_no_equal_sign() {
        let args = vec!["foo".to_string(), "bar=baz".to_string(), "qux".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("bar".to_string(), "baz".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn test_kv_multiple_equals() {
        let args = vec!["k=v=extra".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("k".to_string(), "v=extra".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn test_kv_adversarial() {
        let long_key = "k".repeat(10_000);
        let long_val = "v".repeat(10_000);
        let args = vec![
            format!("{}={}", long_key, long_val),
            "  key  =  value  ".to_string(),
            "😀=🚀".to_string(),
            "\u{0}=null".to_string(),
        ];
        let map = kv(&args);
        assert_eq!(map.get("  key  "), Some(&"  value  ".to_string()));
        assert_eq!(map.get("😀"), Some(&"🚀".to_string()));
        assert_eq!(map.get("\u{0}"), Some(&"null".to_string()));
        assert_eq!(map.get(&long_key), Some(&long_val));
    }
}
