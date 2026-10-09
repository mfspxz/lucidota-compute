# Burn execution exec-19d9bd6860ce

- ts: 2026-10-08T20:24:23Z
- lane: nvidia
- task_id: task-c02dfe2477fa
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for reject_unknown in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a3a1f69c6fbb755d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17642
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-19d9bd6860ce"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-19d9bd6860ce.txt

## Output excerpt

#[cfg(test)]
mod tests_reject_unknown {
    use super::reject_unknown;
    use std::collections::BTreeMap;
    use std::process::ExitCode;

    #[test]
    fn test_empty_input_ok() {
        let kv = BTreeMap::new();
        let known = &[];
        assert_eq!(reject_unknown(kv, known), Ok(()));
    }

    #[test]
    fn test_only_known_keys_ok() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "1".to_string());
        kv.insert("statement".to_string(), "stmt".to_string());
        let known = &["id", "statement"];
        assert_eq!(reject_unknown(kv, known), Ok(()));
    }

    #[test]
    fn test_boundary_case_known_subset_with_extra_known() {
        // Different case should be treated as unknown
        let mut kv = BTreeMap::new();
        kv.insert("Id".to_string(), "1".to_string());
        let known = &["id"];
        assert_eq!(reject_unknown(kv, known), Err(ExitCode::from(2)));
    }

    #[test]
    fn test_single_unknown_key_error() {
        let mut kv = BTreeMap::new();
        kv.insert("foo".to_string(), "bar".to_string());
        let known = &["id"];
        assert_eq!(reject_unknown(kv, known), Err(ExitCode::from(2)));
    }

    #[test]
    fn test_multiple_unknown_keys_error() {
        let mut kv = BTreeMap::new();
        kv.insert("a".to_string(), "1".to_string());
        kv.insert("b".to_string(), "2".to_string());
        let known = &["c"];
        assert_eq!(reject_unknown(kv, known), Err(ExitCode::from(2)));
    }

    #[test]
    fn test_adversarial_many_keys_with_empty_known() {
        // Hostile caller supplies a large map while providing no known keys.
        let mut kv = BTreeMap::new();
        for i in 0..10_000 {
            kv.insert(format!("key{}", i), "value".to_string());
        }
        let known: &[&str] = &[];
        assert_eq!(reject_unknown(kv, known), Err(ExitCode::from(2)));
    }
}
