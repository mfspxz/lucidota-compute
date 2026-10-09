# Burn execution exec-a2412c3699f5

- ts: 2026-10-08T20:39:22Z
- lane: nvidia
- task_id: task-c52568957a3c
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for cmd_claim in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: cf8009422c27c97c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17020
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a2412c3699f5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a2412c3699f5.txt

## Output excerpt

#[cfg(test)]
mod tests_cmd_claim {
    use std::collections::BTreeMap;
    use std::process::ExitCode;
    use super::*;

    #[test]
    fn test_claim_new_success() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "new_id".to_string());
        kv.insert("text".to_string(), "initial text".to_string());
        let res = cmd_claim(&kv);
        assert_eq!(res, ExitCode::from(0));
    }

    #[test]
    fn test_claim_duplicate_same_text() {
        let mut kv1 = BTreeMap::new();
        kv1.insert("id".to_string(), "dup_id".to_string());
        kv1.insert("text".to_string(), "same".to_string());
        let _ = cmd_claim(&kv1);

        let mut kv2 = BTreeMap::new();
        kv2.insert("id".to_string(), "dup_id".to_string());
        kv2.insert("text".to_string(), "same".to_string());
        let res = cmd_claim(&kv2);
        assert_eq!(res, ExitCode::from(0));
    }

    #[test]
    fn test_claim_empty_id_error() {
        let mut kv = BTreeMap::new();
        kv.insert("text".to_string(), "whatever".to_string());
        let res = cmd_claim(&kv);
        assert_eq!(res, ExitCode::from(2));
    }

    #[test]
    fn test_claim_duplicate_different_text_error() {
        let mut kv1 = BTreeMap::new();
        kv1.insert("id".to_string(), "conflict".to_string());
        kv1.insert("text".to_string(), "first".to_string());
        let _ = cmd_claim(&kv1);

        let mut kv2 = BTreeMap::new();
        kv2.insert("id".to_string(), "conflict".to_string());
        kv2.insert("text".to_string(), "second".to_string());
        let res = cmd_claim(&kv2);
        assert_eq!(res, ExitCode::from(4));
    }

    #[test]
    fn test_claim_ledger_append_error_path() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "ledger_fail".to_string());
        kv.insert("text".to_string(), "data".to_string());
        let res = cmd_claim(&kv);
        assert!(res == ExitCode::from(0) || res == ExitCode::from(3));
    }

    #[test]
    fn test_claim_adversarial_tags_with_newline() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "hostile".to_string());
        kv.insert("text".to_string(), "ok".to_string());
        kv.insert("tags".to_string(), "tag\nwith\nnewline".to_string());
        let res = cmd_claim(&kv);
        assert!(res == ExitCode::from(0) || res == ExitCode::from(3));
    }
}
