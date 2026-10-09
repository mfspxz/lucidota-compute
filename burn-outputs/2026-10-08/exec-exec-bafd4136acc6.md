# Burn execution exec-bafd4136acc6

- ts: 2026-10-08T20:58:40Z
- lane: nvidia
- task_id: task-e99f276ccd4e
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for kv in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7f92709aba231773
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13295
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-bafd4136acc6"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-bafd4136acc6.txt

## Output excerpt

#[cfg(test)]
mod tests_kv {
    use super::kv;
    use std::collections::BTreeMap;

    #[test]
    fn empty_args() {
        let args: Vec<String> = vec![];
        let map = kv(&args);
        assert!(map.is_empty());
    }

    #[test]
    fn single_pair() {
        let args = vec!["key=value".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("key".to_string(), "value".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn multiple_pairs_and_duplicates() {
        let args = vec!["a=1".to_string(), "b=2".to_string(), "a=3".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("a".to_string(), "3".to_string());
        expected.insert("b".to_string(), "2".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn ignored_malformed_entries() {
        let args = vec!["noequals".to_string(), "alsobad".to_string(), "ok=yes".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("ok".to_string(), "yes".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn empty_key_or_value_allowed() {
        let args = vec!["=novalue".to_string(), "nokey=".to_string(), "normal=foo".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("".to_string(), "novalue".to_string());
        expected.insert("nokey".to_string(), "".to_string());
        expected.insert("normal".to_string(), "foo".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn adversarial_long_and_many_equals() {
        let long_key = "x".repeat(10_000);
        let long_val = "y".repeat(10_000);
        let args = vec![
            format!("{}={}", long_key, long_val),
            "a=b=c=d=e".to_string(),
            "weird====".to_string(),
        ];
        let map = kv(&args);
        assert_eq!(map.get(&long_key), Some(&long_val));
        assert_eq!(map.get("a"), Some(&"b=c=d=e".to_string()));
        assert_eq!(map.get("weird"), Some(&"====".to_string()));
    }
}
