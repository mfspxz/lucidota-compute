# Burn execution exec-d684a9ec3bb8

- ts: 2026-10-08T20:35:59Z
- lane: nvidia
- task_id: task-1deea8c6b2c5
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for kv in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7406d6b67e313ef3
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14461
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d684a9ec3bb8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d684a9ec3bb8.txt

## Output excerpt

#[cfg(test)]
mod tests_kv {
    use super::kv;
    use std::collections::BTreeMap;

    #[test]
    fn test_empty() {
        let args: Vec<String> = vec![];
        let map = kv(&args);
        assert!(map.is_empty());
    }

    #[test]
    fn test_single() {
        let args = vec!["key=value".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("key".to_string(), "value".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn test_multiple_and_duplicates() {
        let args = vec!["a=1".to_string(), "b=2".to_string(), "a=3".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("a".to_string(), "3".to_string());
        expected.insert("b".to_string(), "2".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn test_malformed_ignored() {
        let args = vec!["noequals".to_string(), "also".to_string(), "ok=yes".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("ok".to_string(), "yes".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn test_value_contains_eq() {
        let args = vec!["k=v=ue".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("k".to_string(), "v=ue".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn test_adversarial_long_input() {
        let long = "x".repeat(10_000);
        let args = vec![format!("{}={}", long, long)];
        let map = kv(&args);
        assert_eq!(map.get(&long), Some(&long));
    }
}
