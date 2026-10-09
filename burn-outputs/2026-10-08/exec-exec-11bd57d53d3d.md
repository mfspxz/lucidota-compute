# Burn execution exec-11bd57d53d3d

- ts: 2026-10-08T20:29:54Z
- lane: nvidia
- task_id: task-a37c74e32fa8
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for kv in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: fb462bd2b1e6bccb
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 36775
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-11bd57d53d3d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-11bd57d53d3d.txt

## Output excerpt

#[cfg(test)]
mod tests_kv {
    use super::kv;
    use std::collections::BTreeMap;

    #[test]
    fn test_empty() {
        assert_eq!(kv(&[]), BTreeMap::new());
    }

    #[test]
    fn test_single_pair() {
        let args = vec!["key=value".to_string()];
        let mut expected = BTreeMap::new();
        expected.insert("key".to_string(), "value".to_string());
        assert_eq!(kv(&args), expected);
    }

    #[test]
    fn test_multiple_pairs() {
        let args = vec!["a=1".to_string(), "b=2".to_string(), "c=3".to_string()];
        let mut expected = BTreeMap::new();
        expected.insert("a".to_string(), "1".to_string());
        expected.insert("b".to_string(), "2".to_string());
        expected.insert("c".to_string(), "3".to_string());
        assert_eq!(kv(&args), expected);
    }

    #[test]
    fn test_ignore_malformed() {
        let args = vec!["good=val".to_string(), "bad".to_string(), "another=thing".to_string()];
        let mut expected = BTreeMap::new();
        expected.insert("good".to_string(), "val".to_string());
        expected.insert("another".to_string(), "thing".to_string());
        assert_eq!(kv(&args), expected);
    }

    #[test]
    fn test_value_contains_eq() {
        let args = vec!["k=v=ue".to_string()];
        let mut expected = BTreeMap::new();
        expected.insert("k".to_string(), "v=ue".to_string());
        assert_eq!(kv(&args), expected);
    }

    #[test]
    fn test_adversarial_many_equals() {
        let args = vec![
            "===".to_string(),
            "a===b".to_string(),
            "=c".to_string(),
            "d=".to_string(),
        ];
        let mut expected = BTreeMap::new();
        expected.insert("".to_string(), "==".to_string()); // from "==="
        expected.insert("a".to_string(), "==b".to_string()); // from "a===b"
        expected.insert("".to_string(), "c".to_string()); // from "=c" overwrites previous empty key
        expected.insert("d".to_string(), "".to_string()); // from "d="
        assert_eq!(kv(&args), expected);
    }
}
