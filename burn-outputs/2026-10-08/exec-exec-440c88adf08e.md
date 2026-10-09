# Burn execution exec-440c88adf08e

- ts: 2026-10-08T20:55:33Z
- lane: nvidia
- task_id: task-9f9e4836db41
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for kv in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 41f06fb16f85a542
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21898
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-440c88adf08e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-440c88adf08e.txt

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
    fn test_multiple_pairs_and_ignores_non_pairs() {
        let args = vec![
            "a=1".to_string(),
            "b".to_string(),
            "c=2".to_string(),
            "d=".to_string(),
        ];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("a".to_string(), "1".to_string());
        expected.insert("c".to_string(), "2".to_string());
        expected.insert("d".to_string(), "".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn test_split_on_first_equal() {
        let args = vec!["weird===value".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("weird".to_string(), "==value".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn test_large_number_of_entries() {
        let args: Vec<String> = (0..1000)
            .map(|i| format!("k{}={}", i, i))
            .collect();
        let map = kv(&args);
        assert_eq!(map.len(), 1000);
        for i in 0..1000 {
            assert_eq!(
                map.get(&format!("k{}", i)).unwrap(),
                &format!("{}", i)
            );
        }
    }

    #[test]
    fn test_adversarial_unicode_and_long_values() {
        let args = vec![
            "🚀=🌟".to_string(),
            "🔟🔟🔟🔟🔟🔟🔟🔟🔟🔟=🔟🔟🔟🔟🔟🔟🔟🔟🔟🔟".to_string(),
            "a=".to_string(),
            "=b".to_string(),
        ];
        let map = kv(&args);
        assert_eq!(map.get("🚀").unwrap(), "🌟");
        assert_eq!(
            map.get("🔟🔟🔟🔟🔟🔟🔟🔟🔟🔟").unwrap(),
            "🔟🔟🔟🔟🔟🔟🔟🔟🔟🔟"
        );
        assert_eq!(map.get("a").unwrap(), "");
        assert_eq!(map.get("").unwrap(), "b");
    }
}
