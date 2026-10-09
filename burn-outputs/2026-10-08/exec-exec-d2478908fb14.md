# Burn execution exec-d2478908fb14

- ts: 2026-10-08T20:40:30Z
- lane: nvidia
- task_id: task-76424b46b3f7
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for reject_unknown in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2fa1278f309c2716
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15846
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d2478908fb14"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d2478908fb14.txt

## Output excerpt

#[cfg(test)]
mod tests_reject_unknown {
    use super::{reject_unknown, ExitCode};
    use std::collections::BTreeMap;

    #[test]
    fn happy_path_no_unknown() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "1".to_string());
        kv.insert("statement".to_string(), "stmt".to_string());
        assert_eq!(reject_unknown(&kv, &["id", "statement"]), Ok(()));
    }

    #[test]
    fn happy_path_known_subset_with_extra_known() {
        let mut kv = BTreeMap::new();
        kv.insert("scope".to_string(), "global".to_string());
        kv.insert("authority".to_string(), "alice".to_string());
        assert_eq!(
            reject_unknown(&kv, &["scope", "authority", "unused"]),
            Ok(())
        );
    }

    #[test]
    fn boundary_empty_kv_and_known() {
        let kv = BTreeMap::new();
        assert_eq!(reject_unknown(&kv, &[]), Ok(()));
        assert_eq!(reject_unknown(&kv, &["id"]), Ok(()));
    }

    #[test]
    fn error_path_single_unknown() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "1".to_string());
        kv.insert("foo".to_string(), "bar".to_string());
        assert_eq!(
            reject_unknown(&kv, &["id"]),
            Err(ExitCode::from(2))
        );
    }

    #[test]
    fn error_path_multiple_unknown() {
        let mut kv = BTreeMap::new();
        kv.insert("a".to_string(), "1".to_string());
        kv.insert("b".to_string(), "2".to_string());
        kv.insert("c".to_string(), "3".to_string());
        assert_eq!(
            reject_unknown(&kv, &["a"]),
            Err(ExitCode::from(2))
        );
    }

    #[test]
    fn adversarial_unicode_and_long_keys() {
        let mut kv = BTreeMap::new();
        kv.insert("🚀".to_string(), "rocket".to_string());
        let long_key = "x".repeat(10_000);
        kv.insert(long_key.clone(), "value".to_string());
        assert_eq!(
            reject_unknown(&kv, &["id"]),
            Err(ExitCode::from(2))
        );
    }
}
