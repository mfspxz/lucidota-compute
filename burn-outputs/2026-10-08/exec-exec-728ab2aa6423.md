# Burn execution exec-728ab2aa6423

- ts: 2026-10-08T20:52:23Z
- lane: nvidia
- task_id: task-dc08ba8fb075
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for cmd_claim in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7a9805d2a77d736b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21056
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-728ab2aa6423"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-728ab2aa6423.txt

## Output excerpt

#[cfg(test)]
mod tests_cmd_claim {
    use super::*;
    use std::collections::BTreeMap;
    use std::process::ExitCode;

    #[test]
    fn test_claim_new() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "new_claim".to_string());
        kv.insert("text".to_string(), "initial text".to_string());
        assert_eq!(cmd_claim(&kv), ExitCode::from(0));
    }

    #[test]
    fn test_claim_duplicate_same_text() {
        // Record first claim
        let mut kv1 = BTreeMap::new();
        kv1.insert("id".to_string(), "dup_id".to_string());
        kv1.insert("text".to_string(), "same".to_string());
        let _ = cmd_claim(&kv1);
        // Attempt to record same id/text again
        let mut kv2 = BTreeMap::new();
        kv2.insert("id".to_string(), "dup_id".to_string());
        kv2.insert("text".to_string(), "same".to_string());
        assert_eq!(cmd_claim(&kv2), ExitCode::from(0));
    }

    #[test]
    fn test_claim_boundary_long_id() {
        let long_id = std::iter::repeat('z').take(512).collect::<String>();
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), long_id.clone());
        kv.insert("text".to_string(), "boundary".to_string());
        assert_eq!(cmd_claim(&kv), ExitCode::from(0));
    }

    #[test]
    fn test_claim_error_missing_id() {
        let mut kv = BTreeMap::new();
        kv.insert("text".to_string(), "missing id".to_string());
        assert_eq!(cmd_claim(&kv), ExitCode::from(2));
    }

    #[test]
    fn test_claim_error_duplicate_different_text() {
        // First claim
        let mut kv1 = BTreeMap::new();
        kv1.insert("id".to_string(), "conflict".to_string());
        kv1.insert("text".to_string(), "first".to_string());
        let _ = cmd_claim(&kv1);
        // Second claim with same id but different text
        let mut kv2 = BTreeMap::new();
        kv2.insert("id".to_string(), "conflict".to_string());
        kv2.insert("text".to_string(), "different".to_string());
        assert_eq!(cmd_claim(&kv2), ExitCode::from(4));
    }

    #[test]
    fn test_claim_adversarial_tags_injection() {
        // Malicious tags payload with quotes, escapes, and newlines
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "adversarial".to_string());
        kv.insert("text".to_string(), "payload".to_string());
        kv.insert(
            "tags".to_string(),
            r#"{"bad":"\"\\n\\r\t","more":[1,2,3],"extra":"' OR 1=1 --"}"#.to_string(),
        );
        let result = cmd_claim(&kv);
        // Should not panic; either succeed or fail via ledger error (code 3)
        assert!(result == ExitCode::from(0) || result == ExitCode::from(3));
    }
}
