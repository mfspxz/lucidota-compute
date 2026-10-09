# Burn execution exec-603d7a0e34ae

- ts: 2026-10-08T20:19:53Z
- lane: nvidia
- task_id: task-16f40a8d6da7
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for kv in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c23e84590432b12b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16063
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-603d7a0e34ae"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-603d7a0e34ae.txt

## Output excerpt

#[cfg(test)]
mod tests_kv {
    use super::kv;
    use std::collections::BTreeMap;

    #[test]
    fn test_empty_input() {
        let args: Vec<String> = vec![];
        let map = kv(&args);
        assert!(map.is_empty());
    }

    #[test]
    fn test_single_valid_pair() {
        let args = vec!["foo=bar".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("foo".to_string(), "bar".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn test_multiple_pairs_last_wins() {
        let args = vec!["x=1".to_string(), "y=2".to_string(), "x=3".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("x".to_string(), "3".to_string());
        expected.insert("y".to_string(), "2".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn test_all_malformed_yields_empty() {
        let args = vec!["novaule".to_string(), "alsobad".to_string(), "nope".to_string()];
        let map = kv(&args);
        assert!(map.is_empty());
    }

    #[test]
    fn test_args_without_equals_are_skipped() {
        let args = vec!["hello".to_string(), "world=ok".to_string(), "foo".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("world".to_string(), "ok".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn test_adversarial_multiple_equals_in_value() {
        let args = vec!["a=b=c=d=e".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("a".to_string(), "b=c=d=e".to_string());
        assert_eq!(map, expected);
    }
}
