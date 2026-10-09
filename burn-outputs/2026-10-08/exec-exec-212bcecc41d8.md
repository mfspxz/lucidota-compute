# Burn execution exec-212bcecc41d8

- ts: 2026-10-08T20:39:16Z
- lane: nvidia
- task_id: task-4d8ff626002a
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for kv in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4ec7ec8021c36238
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16939
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-212bcecc41d8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-212bcecc41d8.txt

## Output excerpt

#[cfg(test)]
mod tests_kv {
    use super::kv;
    use std::collections::BTreeMap;

    #[test]
    fn test_kv_empty() {
        assert_eq!(kv(&[]), BTreeMap::new());
    }

    #[test]
    fn test_kv_simple() {
        let args = vec!["foo=bar".to_string()];
        let mut expected = BTreeMap::new();
        expected.insert("foo".to_string(), "bar".to_string());
        assert_eq!(kv(&args), expected);
    }

    #[test]
    fn test_kv_duplicate_keys() {
        let args = vec![
            "a=1".to_string(),
            "a=2".to_string(),
            "b=3".to_string(),
        ];
        let mut expected = BTreeMap::new();
        expected.insert("a".to_string(), "2".to_string());
        expected.insert("b".to_string(), "3".to_string());
        assert_eq!(kv(&args), expected);
    }

    #[test]
    fn test_kv_no_equals() {
        let args = vec!["novaule".to_string(), "also".to_string()];
        assert_eq!(kv(&args), BTreeMap::new());
    }

    #[test]
    fn test_kv_mixed_valid_invalid() {
        let args = vec![
            "bad".to_string(),
            "good=yes".to_string(),
            "anotherbad".to_string(),
            "num=42".to_string(),
        ];
        let mut expected = BTreeMap::new();
        expected.insert("good".to_string(), "yes".to_string());
        expected.insert("num".to_string(), "42".to_string());
        assert_eq!(kv(&args), expected);
    }

    #[test]
    fn test_kv_adversarial() {
        let huge = "x".repeat(10_000);
        let args = vec![
            format!("unicode_🚀={}", huge),
            "normal=value".to_string(),
            "multiple====equals".to_string(),
            "".to_string(),
            "=value".to_string(),
            "key=".to_string(),
        ];
        let mut expected = BTreeMap::new();
        expected.insert("unicode_🚀".to_string(), huge);
        expected.insert("normal".to_string(), "value".to_string());
        expected.insert("multiple".to_string(), "===equals".to_string());
        expected.insert("".to_string(), "value".to_string());
        expected.insert("key".to_string(), "".to_string());
        assert_eq!(kv(&args), expected);
    }
}
