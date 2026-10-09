# Burn execution exec-87f65a808f6c

- ts: 2026-10-08T20:37:07Z
- lane: nvidia
- task_id: task-295be1b2e425
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for kv in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b2b6a7281a5dcb86
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14129
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-87f65a808f6c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-87f65a808f6c.txt

## Output excerpt

#[cfg(test)]
mod tests_kv {
    use super::*;
    use std::collections::BTreeMap;

    #[test]
    fn kv_empty_input() {
        let args: Vec<String> = vec![];
        let map = kv(&args);
        assert!(map.is_empty());
    }

    #[test]
    fn kv_simple_pair() {
        let args = vec!["key=value".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("key".to_string(), "value".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn kv_multiple_pairs_and_duplicates() {
        let args = vec![
            "a=1".to_string(),
            "b=2".to_string(),
            "a=3".to_string(),
        ];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("a".to_string(), "3".to_string());
        expected.insert("b".to_string(), "2".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn kv_ignores_malformed_without_equal() {
        let args = vec!["noglue".to_string(), "ok=yes".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("ok".to_string(), "yes".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn kv_handles_empty_key_or_value() {
        let args = vec!["=value".to_string(), "key=".to_string(), "=".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("".to_string(), "".to_string());
        expected.insert("key".to_string(), "".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn kv_adversarial_unicode_and_spaces() {
        let args = vec![
            "😀=👍".to_string(),
            " key with spaces = value with spaces ".to_string(),
            "multiple===equals".to_string(),
        ];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("😀".to_string(), "👍".to_string());
        expected.insert(" key with spaces ".to_string(), " value with spaces ".to_string());
        expected.insert("multiple".to_string(), "==equals".to_string());
        assert_eq!(map, expected);
    }
}
