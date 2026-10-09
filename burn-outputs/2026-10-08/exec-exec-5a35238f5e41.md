# Burn execution exec-5a35238f5e41

- ts: 2026-10-08T21:06:31Z
- lane: nvidia
- task_id: task-54baa3ba9de9
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for kv in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 98d9cb546ceecc49
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18827
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5a35238f5e41"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5a35238f5e41.txt

## Output excerpt

#[cfg(test)]
mod tests_kv {
    use super::*;
    use std::collections::BTreeMap;

    #[test]
    fn kv_empty() {
        let args: Vec<String> = vec![];
        let map = kv(&args);
        assert!(map.is_empty());
    }

    #[test]
    fn kv_single_pair() {
        let args = vec!["key=value".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("key".to_string(), "value".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn kv_multiple_pairs_and_duplicates() {
        let args = vec!["a=1".to_string(), "b=2".to_string(), "a=3".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("a".to_string(), "3".to_string());
        expected.insert("b".to_string(), "2".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn kv_ignores_malformed_no_equal() {
        let args = vec!["novals".to_string(), "ok=yes".to_string()];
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
        expected.insert("".to_string(), "value".to_string());
        expected.insert("key".to_string(), "".to_string());
        expected.insert("".to_string(), "".to_string());
        assert_eq!(map.get("").unwrap(), "");
        assert_eq!(map.get("key").unwrap(), "");
        assert_eq!(map.len(), 2);
    }

    #[test]
    fn kv_adversarial_unicode_and_spaces() {
        let args = vec![
            "  key  =  value  ".to_string(),
            "😀=👍".to_string(),
            "a=b=c".to_string(),
        ];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("  key  ".to_string(), "  value  ".to_string());
        expected.insert("😀".to_string(), "👍".to_string());
        expected.insert("a".to_string(), "b=c".to_string());
        assert_eq!(map, expected);
    }
}
