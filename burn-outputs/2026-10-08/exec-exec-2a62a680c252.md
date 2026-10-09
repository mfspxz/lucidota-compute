# Burn execution exec-2a62a680c252

- ts: 2026-10-08T20:27:30Z
- lane: nvidia
- task_id: task-4e6e4079772b
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for reject_unknown in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b8b896dac75b5efd
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12079
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2a62a680c252"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2a62a680c252.txt

## Output excerpt

#[cfg(test)]
mod tests_reject_unknown {
    use super::*;
    use std::collections::BTreeMap;

    #[test]
    fn test_empty_input_accepts() {
        let kv: BTreeMap<String, String> = BTreeMap::new();
        let known: &[&str] = &[];
        assert_eq!(reject_unknown(&kv, known), Ok(()));
    }

    #[test]
    fn test_only_known_keys_accepts() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "1".to_string());
        kv.insert("statement".to_string(), "s".to_string());
        let known = &["id", "statement"];
        assert_eq!(reject_unknown(&kv, known), Ok(()));
    }

    #[test]
    fn test_boundary_known_empty_any_key_rejects() {
        let mut kv = BTreeMap<String, String>();
        kv.insert("x".to_string(), "y".to_string());
        let known: &[&str] = &[];
        assert_eq!(reject_unknown(&kv, known), Err(ExitCode::from(2)));
    }

    #[test]
    fn test_single_unknown_key_rejects() {
        let mut kv = BTreeMap<String, String>();
        kv.insert("foo".to_string(), "bar".to_string());
        let known = &["id"];
        assert_eq!(reject_unknown(&kv, known), Err(ExitCode::from(2)));
    }

    #[test]
    fn test_multiple_unknown_keys_rejects() {
        let mut kv = BTreeMap<String, String>();
        kv.insert("a".to_string(), "1".to_string());
        kv.insert("b".to_string(), "2".to_string());
        let known = &["c"];
        assert_eq!(reject_unknown(&kv, known), Err(ExitCode::from(2)));
    }

    #[test]
    fn test_adversarial_case_mismatch_rejects() {
        let mut kv = BTreeMap<String, String>();
        kv.insert("Id".to_string(), "1".to_string()); // different case
        let known = &["id"];
        assert_eq!(reject_unknown(&kv, known), Err(ExitCode::from(2)));
    }
}
