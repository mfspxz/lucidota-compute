# Burn execution exec-681a90b7ae3d

- ts: 2026-10-08T20:43:36Z
- lane: nvidia
- task_id: task-de58dfc45d5e
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for kv in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: bbf10e57111dc611
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14705
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-681a90b7ae3d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-681a90b7ae3d.txt

## Output excerpt

#[cfg(test)]
mod tests_kv {
    use super::*;
    use std::collections::BTreeMap;

    #[test]
    fn kv_parses_simple_pairs() {
        let args = vec!["foo=bar".to_string(), "baz=qux".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("foo".to_string(), "bar".to_string());
        expected.insert("baz".to_string(), "qux".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn kv_ignores_malformed_without_equals() {
        let args = vec!["foo".to_string(), "bar=baz".to_string(), "naked".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("bar".to_string(), "baz".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn kv_splits_only_first_equals() {
        let args = vec!["a=b=c".to_string(), "d=e".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("a".to_string(), "b=c".to_string());
        expected.insert("d".to_string(), "e".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn kv_allows_empty_key() {
        let args = vec!["=value".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("".to_string(), "value".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn kv_allows_empty_value() {
        let args = vec!["key=".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("key".to_string(), "".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn kv_adversarial_unicode_and_whitespace() {
        let args = vec![
            "  key  =  value  ".to_string(),
            "😀=👍".to_string(),
            "a=b=c=d=e".to_string(),
            "".to_string(),
            "=".to_string(),
        ];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("  key  ".to_string(), "  value  ".to_string());
        expected.insert("😀".to_string(), "👍".to_string());
        expected.insert("a".to_string(), "b=c=d=e".to_string());
        expected.insert("".to_string(), "".to_string());
        assert_eq!(map, expected);
    }
}
