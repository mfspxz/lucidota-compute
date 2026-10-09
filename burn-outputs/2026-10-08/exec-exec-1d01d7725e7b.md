# Burn execution exec-1d01d7725e7b

- ts: 2026-10-08T20:48:48Z
- lane: nvidia
- task_id: task-ec73613eb05c
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for kv in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6b1fbcf093cdaf5a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 7735
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1d01d7725e7b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1d01d7725e7b.txt

## Output excerpt

#[cfg(test)]
mod tests_kv {
    use super::*;
    use std::collections::BTreeMap;

    #[test]
    fn test_kv_empty() {
        assert_eq!(kv(&[]), BTreeMap::new());
    }

    #[test]
    fn test_kv_single() {
        let args = vec!["key=value".to_string()];
        let mut expected = BTreeMap::new();
        expected.insert("key".into(), "value".into());
        assert_eq!(kv(&args), expected);
    }

    #[test]
    fn test_kv_multiple_and_duplicates() {
        let args = vec![
            "a=1".to_string(),
            "b=2".to_string(),
            "a=3".to_string(),
        ];
        let mut expected = BTreeMap::new();
        expected.insert("a".into(), "3".into());
        expected.insert("b".into(), "2".into());
        assert_eq!(kv(&args), expected);
    }

    #[test]
    fn test_kv_no_equal_sign() {
        let args = vec!["nov".to_string()];
        let expected: BTreeMap<String, String> = BTreeMap::new();
        assert_eq!(kv(&args), expected);
    }

    #[test]
    fn test_kv_empty_key_or_value() {
        let args = vec!["=value".to_string(), "key=".to_string()];
        let mut expected = BTreeMap::new();
        expected.insert("".into(), "value".into());
        expected.insert("key".into(), "".into());
        assert_eq!(kv(&args), expected);
    }

    #[test]
    fn test_kv_adversarial_with_nuls_and_newlines() {
        let args = vec![
            "key=\0value".to_string(),
            "\n=test".to_string(),
        ];
        let mut expected = BTreeMap::new();
        expected.insert("key".into(), "\0value".into());
        expected.insert("\n".into(), "test".into());
        assert_eq!(kv(&args), expected);
    }
}
