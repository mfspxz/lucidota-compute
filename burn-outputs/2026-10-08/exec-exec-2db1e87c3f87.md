# Burn execution exec-2db1e87c3f87

- ts: 2026-10-08T20:23:05Z
- lane: nvidia
- task_id: task-ee3105ceef97
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for kv in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9dcad2c17b814d32
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14954
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2db1e87c3f87"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2db1e87c3f87.txt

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
    fn test_kv_no_equals() {
        let args = vec!["foo".to_string(), "bar".to_string()];
        let map = kv(&args);
        assert!(map.is_empty());
    }

    #[test]
    fn test_kv_single_pair() {
        let args = vec!["key=value".to_string()];
        let mut expected = BTreeMap::new();
        expected.insert("key".to_string(), "value".to_string());
        assert_eq!(kv(&args), expected);
    }

    #[test]
    fn test_kv_multiple_pairs() {
        let args = vec!["a=1".to_string(), "b=2".to_string(), "c=3".to_string()];
        let mut expected = BTreeMap::new();
        expected.insert("a".to_string(), "1".to_string());
        expected.insert("b".to_string(), "2".to_string());
        expected.insert("c".to_string(), "3".to_string());
        assert_eq!(kv(&args), expected);
    }

    #[test]
    fn test_kv_duplicate_keys() {
        let args = vec!["x=first".to_string(), "x=second".to_string()];
        let mut expected = BTreeMap::new();
        expected.insert("x".to_string(), "second".to_string());
        assert_eq!(kv(&args), expected);
    }

    #[test]
    fn test_kv_adversarial() {
        let args = vec![
            "=novalue".to_string(),
            "key=".to_string(),
            "==".to_string(),
            "a=b=c".to_string(),
        ];
        let mut expected = BTreeMap::new();
        expected.insert("".to_string(), "novalue".to_string());
        expected.insert("key".to_string(), "".to_string());
        expected.insert("".to_string(), "".to_string()); // from "=="
        expected.insert("a".to_string(), "b=c".to_string()); // from "a=b=c"
        // duplicate empty key: last wins ("")
        let mut final_expected = BTreeMap::new();
        final_expected.insert("".to_string(), "".to_string());
        final_expected.insert("key".to_string(), "".to_string());
        final_expected.insert("a".to_string(), "b=c".to_string());
        assert_eq!(kv(&args), final_expected);
    }
}
