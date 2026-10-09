# Burn execution exec-f27b19586e22

- ts: 2026-10-08T20:50:06Z
- lane: nvidia
- task_id: task-40cc42f8426b
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for reject_unknown in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5113684f88c06b4c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 10902
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f27b19586e22"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f27b19586e22.txt

## Output excerpt

#[cfg(test)]
mod tests_reject_unknown {
    use super::*;
    use std::collections::BTreeMap;

    #[test]
    fn test_reject_unknown_empty() {
        let kv = BTreeMap::new();
        let known: &[&str] = &[];
        assert_eq!(reject_unknown(&kv, known), Ok(()));
    }

    #[test]
    fn test_reject_unknown_all_known() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "1".to_string());
        kv.insert("statement".to_string(), "s".to_string());
        let known = &["id", "statement"];
        assert_eq!(reject_unknown(&kv, known), Ok(()));
    }

    #[test]
    fn test_reject_unknown_boundary_known_plus_extra_known() {
        let mut kv = BTreeMap::new();
        kv.insert("scope".to_string(), "global".to_string());
        let known = &["scope", "authority"];
        assert_eq!(reject_unknown(&kv, known), Ok(()));
    }

    #[test]
    fn test_reject_unknown_single_error() {
        let mut kv = BTreeMap::new();
        kv.insert("foo".to_string(), "bar".to_string());
        let known = &["id"];
        assert_eq!(reject_unknown(&kv, known), Err(super::ExitCode::from(2)));
    }

    #[test]
    fn test_reject_unknown_multiple_errors() {
        let mut kv = BTreeMap::new();
        kv.insert("a".to_string(), "1".to_string());
        kv.insert("b".to_string(), "2".to_string());
        let known = &[];
        assert_eq!(reject_unknown(&kv, known), Err(super::ExitCode::from(2)));
    }

    #[test]
    fn test_reject_unknown_adversarial_unicode() {
        let mut kv = BTreeMap::new();
        kv.insert("а".to_string(), "value".to_string()); // Cyrillic 'a'
        let known = &["a"]; // Latin 'a'
        assert_eq!(reject_unknown(&kv, known), Err(super::ExitCode::from(2)));

        let mut kv2 = BTreeMap::new();
        kv2.insert("🚀".to_string(), "rocket".to_string());
        assert_eq!(reject_unknown(&kv2, &[]), Err(super::ExitCode::from(2)));
    }
}
