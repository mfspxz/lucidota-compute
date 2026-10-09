# Burn execution exec-e613d10c66f8

- ts: 2026-10-08T21:02:59Z
- lane: nvidia
- task_id: task-24832742d82f
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for kv in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 921d7752a66957aa
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 69225
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e613d10c66f8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e613d10c66f8.txt

## Output excerpt

#[cfg(test)]
mod tests_kv {
    use super::*;
    use std::collections::BTreeMap;

    #[test]
    fn test_kv_single() {
        let args = vec!["foo=bar".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("foo".to_string(), "bar".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn test_kv_multiple_and_ignored() {
        let args = vec![
            "a=1".to_string(),
            "b".to_string(),
            "c=2=extra".to_string(),
            "".to_string(),
            "=value".to_string(),
        ];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("a".to_string(), "1".to_string());
        expected.insert("c".to_string(), "2=extra".to_string());
        expected.insert("".to_string(), "value".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn test_kv_empty_input() {
        let args: Vec<String> = vec![];
        let map = kv(&args);
        let expected: BTreeMap<String, String> = BTreeMap::new();
        assert_eq!(map, expected);
    }

    #[test]
    fn test_kv_duplicate_keys_last_wins() {
        let args = vec!["x=first".to_string(), "x=second".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("x".to_string(), "second".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn test_kv_unicode_and_special() {
        let args = vec![
            "😀=👍".to_string(),
            "key with spaces=value with spaces".to_string(),
            "кей=значение".to_string(),
        ];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("😀".to_string(), "👍".to_string());
        expected.insert("key with spaces".to_string(), "value with spaces".to_string());
        expected.insert("кей".to_string(), "значение".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn test_kv_adversarial_long_value() {
        let long = "a=".to_string() + &"x".repeat(1_000_000);
        let args = vec![long];
        let map = kv(&args);
        assert_eq!(map.get("a").map(|v| v.len()), Some(1_000_000));
    }
}
