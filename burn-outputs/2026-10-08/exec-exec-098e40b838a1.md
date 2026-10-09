# Burn execution exec-098e40b838a1

- ts: 2026-10-08T20:45:48Z
- lane: nvidia
- task_id: task-f42f4c1fe5b3
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for kv in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f0cc45fa113521b9
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21242
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-098e40b838a1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-098e40b838a1.txt

## Output excerpt

#[cfg(test)]
mod tests_kv {
    use super::kv;
    use std::collections::BTreeMap;

    #[test]
    fn test_empty_args() {
        let args: Vec<String> = vec![];
        let map = kv(&args);
        assert!(map.is_empty());
    }

    #[test]
    fn test_single_pair() {
        let args = vec!["key=value".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("key".to_string(), "value".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn test_multiple_pairs_with_ignored() {
        let args = vec![
            "a=1".to_string(),
            "b".to_string(),
            "c=3".to_string(),
            "d=".to_string(),
            "e=f=g".to_string(),
        ];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("a".to_string(), "1".to_string());
        expected.insert("c".to_string(), "3".to_string());
        expected.insert("d".to_string(), "".to_string());
        expected.insert("e".to_string(), "f=g".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn test_no_valid_pairs_returns_empty() {
        let args = vec!["novals".to_string(), "also".to_string()];
        let map = kv(&args);
        assert!(map.is_empty());
    }

    #[test]
    fn test_duplicate_keys_last_wins() {
        let args = vec!["x=first".to_string(), "x=second".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("x".to_string(), "second".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn test_adversarial_long_and_weird() {
        let long_key = "k".repeat(10_000);
        let long_value = "a".repeat(5_000);
        let arg = format!("{}={}", long_key, long_value);
        let args = vec![arg];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert(long_key, long_value);
        assert_eq!(map, expected);

        let null_key = vec![0u8; 5].into_iter().map(|_| '\0').collect::<String>();
        let null_val = "value".to_string();
        let arg2 = format!("{}={}", null_key, null_val);
        let args2 = vec![arg2];
        let map2 = kv(&args2);
        let mut expected2 = BTreeMap::new();
        expected2.insert(null_key, null_val);
        assert_eq!(map2, expected2);
    }
}
