# Burn execution exec-c6ec5548df8f

- ts: 2026-10-08T20:40:32Z
- lane: nvidia
- task_id: task-85fad13cac3b
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for kv in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3ee9d16a48e5b473
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24622
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c6ec5548df8f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c6ec5548df8f.txt

## Output excerpt

#[cfg(test)]
mod tests_kv {
    use super::*;
    use std::collections::BTreeMap;

    #[test]
    fn kv_basic() {
        let args = vec!["id=principle1".to_string(), "statement=hello".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("id".to_string(), "principle1".to_string());
        expected.insert("statement".to_string(), "hello".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn kv_duplicate_keys() {
        let args = vec!["id=first".to_string(), "id=second".to_string()];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("id".to_string(), "second".to_string());
        assert_eq!(map, expected);
    }

    #[test]
    fn kv_empty_args() {
        let args: Vec<String> = vec![];
        let map = kv(&args);
        assert!(map.is_empty());
    }

    #[test]
    fn reject_unknown_detects() {
        let kv = kv(&vec!["foo=bar".to_string(), "baz=qux".to_string()]);
        let known = &["foo"];
        assert!(super::reject_unknown(&kv, known).is_err());
    }

    #[test]
    fn reject_unknown_all_known() {
        let kv = kv(&vec!["foo=bar".to_string()]);
        let known = &["foo"];
        assert!(super::reject_unknown(&kv, known).is_ok());
    }

    #[test]
    fn kv_adversarial() {
        let huge = "a".repeat(10_000);
        let args = vec![
            "".to_string(),
            "=".to_string(),
            "=".to_string() + &huge,
            "key=".to_string(),
            "=value".to_string(),
            "key=value=extra".to_string(),
            "😀=🚀".to_string(),
            "noequals".to_string(),
        ];
        let map = kv(&args);
        let mut expected = BTreeMap::new();
        expected.insert("".to_string(), "value".to_string());
        expected.insert("key".to_string(), "value=extra".to_string());
        expected.insert("😀".to_string(), "🚀".to_string());
        assert_eq!(map, expected);
    }
}
