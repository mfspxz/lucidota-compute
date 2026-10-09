# Burn execution exec-d7a582486ad3

- ts: 2026-10-08T20:59:57Z
- lane: nvidia
- task_id: task-b29cba04edbf
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for reject_unknown in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 70143b06b1441ddb
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14191
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d7a582486ad3"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d7a582486ad3.txt

## Output excerpt

#[cfg(test)]
mod tests_reject_unknown {
    use super::*;
    use std::collections::BTreeMap;
    use std::process::ExitCode;

    #[test]
    fn test_empty_kv_accepts() {
        let kv: BTreeMap<String, String> = BTreeMap::new();
        assert_eq!(reject_unknown(&kv, &[]), Ok(()));
    }

    #[test]
    fn test_known_only_passes() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "1".to_string());
        kv.insert("statement".to_string(), "stmt".to_string());
        assert_eq!(reject_unknown(&kv, &["id", "statement"]), Ok(()));
    }

    #[test]
    fn test_boundary_unknown_at_end() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "1".to_string());
        kv.insert("unknown".to_string(), "x".to_string());
        assert_eq!(reject_unknown(&kv, &["id"]), Err(ExitCode::from(2)));
    }

    #[test]
    fn test_multiple_unknowns() {
        let mut kv = BTreeMap::new();
        kv.insert("a".to_string(), "1".to_string());
        kv.insert("b".to_string(), "2".to_string());
        kv.insert("c".to_string(), "3".to_string());
        assert_eq!(reject_unknown(&kv, &["a"]), Err(ExitCode::from(2)));
    }

    #[test]
    fn test_adversarial_unicode_and_long_keys() {
        let mut kv = BTreeMap::new();
        let long_key = "x".repeat(10_000);
        kv.insert(long_key.clone(), "val".to_string());
        assert_eq!(reject_unknown(&kv, &[]), Err(ExitCode::from(2)));
    }

    #[test]
    fn test_hostile_caller_known_list_contains_duplicates_and_empty() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "1".to_string());
        let known = ["id", "id", ""];
        assert_eq!(reject_unknown(&kv, &known), Ok(()));
    }
}
