# Burn execution exec-695127e4bbf5

- ts: 2026-10-08T20:21:05Z
- lane: nvidia
- task_id: task-0ce8b739fe25
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for reject_unknown in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d18c921ca5449476
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13504
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-695127e4bbf5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-695127e4bbf5.txt

## Output excerpt

#[cfg(test)]
mod tests_reject_unknown {
    use super::reject_unknown;
    use std::collections::BTreeMap;
    use crate::ExitCode;

    #[test]
    fn happy_path_empty_inputs() {
        let kv: BTreeMap<String, String> = BTreeMap::new();
        let known: &[&str] = &[];
        assert_eq!(reject_unknown(&kv, known), Ok(()));
    }

    #[test]
    fn happy_path_only_known_keys() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "1".to_string());
        kv.insert("statement".to_string(), "S".to_string());
        let known = &["id", "statement"];
        assert_eq!(reject_unknown(&kv, known), Ok(()));
    }

    #[test]
    fn happy_path_known_keys_with_extra_known() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "1".to_string());
        kv.insert("statement".to_string(), "S".to_string());
        kv.insert("scope".to_string(), "global".to_string());
        let known = &["id", "statement", "scope", "authority"];
        assert_eq!(reject_unknown(&kv, known), Ok(()));
    }

    #[test]
    fn error_path_single_unknown() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "1".to_string());
        kv.insert("foo".to_string(), "bar".to_string());
        let known = &["id"];
        assert_eq!(reject_unknown(&kv, known), Err(ExitCode::from(2)));
    }

    #[test]
    fn error_path_multiple_unknowns() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "1".to_string());
        kv.insert("foo".to_string(), "bar".to_string());
        kv.insert("baz".to_string(), "qux".to_string());
        let known = &["id"];
        assert_eq!(reject_unknown(&kv, known), Err(ExitCode::from(2)));
    }

    #[test]
    fn adversarial_large_input_and_weird_known() {
        let mut kv = BTreeMap::new();
        for i in 0..10_000 {
            kv.insert(format!("key{}", i), format!("val{}", i));
        }
        // Known list includes an empty string and a very long string to stress contains()
        let known = &["", &"x".repeat(1_000), "key0", "key9999"];
        // Only key0 and key9999 are known; the rest are unknown -> should error
        assert_eq!(reject_unknown(&kv, known), Err(ExitCode::from(2)));
    }
}
