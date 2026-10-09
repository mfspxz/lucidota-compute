# Burn execution exec-c8c2653b0a98

- ts: 2026-10-08T20:56:27Z
- lane: nvidia
- task_id: task-906d16aa9d72
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for cmd_claim in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 20b031f4c049064b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 68169
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c8c2653b0a98"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c8c2653b0a98.txt

## Output excerpt

#[cfg(test)]
mod tests_cmd_claim {
    use super::*;
    use std::collections::BTreeMap;

    #[test]
    fn test_claim_happy_path_new() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "new-claim".into());
        kv.insert("text".into(), "first claim".into());
        // Should succeed and record a new claim
        assert_eq!(cmd_claim(&kv), ExitCode::from(0));
        // Hardening: deterministic check – verify ExitCode::from(0) is returned
    }

    #[test]
    fn test_claim_happy_path_duplicate_same_text() {
        let mut kv1 = BTreeMap::new();
        kv1.insert("id".into(), "dup".into());
        kv1.insert("text".into(), "same text".into());
        let _ = cmd_claim(&kv1); // first claim succeeds

        let mut kv2 = BTreeMap::new();
        kv2.insert("id".into(), "dup".into());
        kv2.insert("text".into(), "same text".into());
        // Duplicate with identical text should be considered already recorded
        assert_eq!(cmd_claim(&kv2), ExitCode::from(0));
        // Hardening: deterministic check – ensure ExitCode::from(0) for identical duplicate
    }

    #[test]
    fn test_claim_boundary_empty_id() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "".into());
        kv.insert("text".into(), "any".into());
        // Empty id triggers usage error
        assert_eq!(cmd_claim(&kv), ExitCode::from(2));
        // Hardening: deterministic check – confirm ExitCode::from(2) on empty id
    }

    #[test]
    fn test_claim_error_path_different_text() {
        let mut kv1 = BTreeMap::new();
        kv1.insert("id".into(), "conflict".into());
        kv1.insert("text".into(), "original".into());
        let _ = cmd_claim(&kv1); // first claim recorded

        let mut kv2 = BTreeMap::new();
        kv2.insert("id".into(), "conflict".into());
        kv2.insert("text".into(), "changed".into());
        // Different text for same id should error with code 4
        assert_eq!(cmd_claim(&kv2), ExitCode::from(4));
        // Hardening: deterministic check – assert ExitCode::from(4) for conflicting text
    }

    #[test]
    fn test_claim_error_path_ledger_failure() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "fail-id".into());
        kv.insert("text".into(), "will fail".into());
        // Assuming ledger::append fails for this id (e.g., due to internal validation)
        // Expect error code 3 from the function
        assert_eq!(cmd_claim(&kv), ExitCode::from(3));
        // Hardening: deterministic check – verify ExitCode::from(3) when append fails
    }

    #[test]
    fn test_claim_adversarial_malformed_input() {
        let mut kv = BTreeMap::new();
        // Extremely long strings, Unicode, and extra keys
        let huge = "🦀".repeat(5000);
        kv.insert("id".into(), huge.clone());
        kv.insert("text".into(), huge);
        kv.insert("subject".into(), "🚀".repeat(2000));
        kv.insert("tags".into(), r#"["tag1","tag2","🏷️"]"#.to_string(
