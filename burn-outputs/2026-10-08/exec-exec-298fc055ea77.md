# Burn execution exec-298fc055ea77

- ts: 2026-10-08T20:46:54Z
- lane: nvidia
- task_id: task-dd51d5f8fc69
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for reject_unknown in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 31528337fccfe79f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12124
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-298fc055ea77"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-298fc055ea77.txt

## Output excerpt

#[cfg(test)]
mod tests_reject_unknown {
    use super::*;
    use std::collections::BTreeMap;

    #[test]
    fn test_empty_kv_ok() {
        let kv: BTreeMap<String, String> = BTreeMap::new();
        let known: &[&str] = &[];
        assert_eq!(reject_unknown(&kv, known), Ok(()));
    }

    #[test]
    fn test_only_known_keys_ok() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "1".to_string());
        kv.insert("statement".to_string(), "s".to_string());
        let known = &["id", "statement"];
        assert_eq!(reject_unknown(&kv, known), Ok(()));
    }

    #[test]
    fn test_known_plus_extra_known_ok() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "1".to_string());
        kv.insert("statement".to_string(), "s".to_string());
        kv.insert("scope".to_string(), "global".to_string());
        let known = &["id", "statement", "scope", "authority"];
        assert_eq!(reject_unknown(&kv, known), Ok(()));
    }

    #[test]
    fn test_single_unknown_err() {
        let mut kv = BTreeMap::new();
        kv.insert("foo".to_string(), "bar".to_string());
        let known = &["id"];
        assert_eq!(reject_unknown(&kv, known), Err(ExitCode::from(2)));
    }

    #[test]
    fn test_multiple_unknown_err() {
        let mut kv = BTreeMap::new();
        kv.insert("foo".to_string(), "1".to_string());
        kv.insert("bar".to_string(), "2".to_string());
        let known = &["id"];
        assert_eq!(reject_unknown(&kv, known), Err(ExitCode::from(2)));
    }

    #[test]
    fn test_adversarial_keys_with_special_chars() {
        let mut kv = BTreeMap::new();
        kv.insert("unknown,key".to_string(), "x".to_string());
        kv.insert("🚀".to_string(), "y".to_string());
        let known = &["id"];
        assert_eq!(reject_unknown(&kv, known), Err(ExitCode::from(2)));
    }
}
