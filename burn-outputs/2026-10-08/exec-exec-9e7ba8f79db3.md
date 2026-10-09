# Burn execution exec-9e7ba8f79db3

- ts: 2026-10-08T20:52:17Z
- lane: nvidia
- task_id: task-2c9149dae530
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for kv in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d5f6c8066b8ef038
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21993
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9e7ba8f79db3"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9e7ba8f79db3.txt

## Output excerpt

#[cfg(test)]
mod tests_kv {
    use super::kv;
    use std::collections::BTreeMap;

    #[test]
    fn test_kv_empty() {
        let args: Vec<String> = vec![];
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
    fn test_kv_multiple_pairs_and_ignored_malformed() {
        let args = vec![
            "a=1".to_string(),
            "b".to_string(),
            "c=2=extra".to_string(),
            "d=".to_string(),
            "=e".to_string(),
        ];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("a".to_string(), "1".to_string());
        expected.insert("c".to_string(), "2=extra".to_string());
        expected.insert("d".to_string(), "".to_string());
        expected.insert("".to_string(), "e".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn test_kv_ignores_entries_without_equals() {
        let args = vec!["foo".to_string(), "bar=baz".to_string(), "qux".to_string()];
        let map = kv(&args);
        assert_eq!(map.len(), 1);
        assert_eq!(map.get("bar"), Some(&"baz".to_string()));
    }

    #[test]
    fn test_kv_does_not_panic_on_weird_unicode() {
        let args = vec!["😀=👍".to_string(), "🚀=🌟".to_string()];
        let map = kv(&args);
        assert_eq!(map.get("😀"), Some(&"👍".to_string()));
        assert_eq!(map.get("🚀"), Some(&"🌟".to_string()));
    }

    #[test]
    fn test_kv_adversarial_large_and_null_bytes() {
        let huge_value = "x".repeat(10_000);
        let arg = format!("key={}", huge_value);
        let map = kv(&[arg]);
        assert_eq!(map.get("key"), Some(&huge_value));

        let mut bytes = Vec::new();
        bytes.push(b'a');
        bytes.push(0u8);
        bytes.push(b'b');
        bytes.push(b'=');
        bytes.push(b'c');
        bytes.push(0u8);
        bytes.push(b'd');
        let strange = String::from_utf8(bytes).expect("utf8");
        let map2 = kv(&[strange]);
        let expected_key = String::from_utf8(vec![0u8, b'a', b'b']).expect("utf8");
        let expected_val = String::from_utf8(vec![b'c', 0u8, b'd']).expect("utf8");
        assert_eq!(map2.get(&expected_key), Some(&expected_val));
    }
}
