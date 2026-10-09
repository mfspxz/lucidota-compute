# Burn execution exec-8e0f9de86e76

- ts: 2026-10-08T20:55:40Z
- lane: nvidia
- task_id: task-07c14dd70e60
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for cmd_assert in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: cdb3d7d82d522edd
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20692
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8e0f9de86e76"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8e0f9de86e76.txt

## Output excerpt

#[cfg(test)]
mod tests_cmd_assert {
    use super::*;
    use std::collections::BTreeMap;

    #[test]
    fn test_assert_happy_path() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "claim1".to_string());
        kv.insert("state".to_string(), "proven".to_string());
        kv.insert("evidence".to_string(), "some evidence".to_string());
        // deterministic check: expect success (0) assuming claim exists in ledger
        let res = cmd_assert(&kv);
        assert_eq!(res, ExitCode::from(0), "assertion should succeed");
    }

    #[test]
    fn test_assert_boundary_empty_id() {
        let mut kv = BTreeMap::new();
        kv.insert("state".to_string(), "proven".to_string());
        kv.insert("evidence".to_string(), "x".to_string());
        // deterministic check: missing id -> error 2
        let res = cmd_assert(&kv);
        assert_eq!(res, ExitCode::from(2), "missing id should error 2");
    }

    #[test]
    fn test_assert_boundary_invalid_state() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "id".to_string());
        kv.insert("state".to_string(), "invalid".to_string());
        kv.insert("evidence".to_string(), "e".to_string());
        // deterministic check: invalid state -> error 2
        let res = cmd_assert(&kv);
        assert_eq!(res, ExitCode::from(2), "invalid state should error 2");
    }

    #[test]
    fn test_assert_error_orphan() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "nonexistent".to_string());
        kv.insert("state".to_string(), "proven".to_string());
        kv.insert("evidence".to_string(), "e".to_string());
        // deterministic check: orphan claim -> error 4
        let res = cmd_assert(&kv);
        assert_eq!(res, ExitCode::from(4), "orphan claim should error 4");
    }

    #[test]
    fn test_assert_error_bad_probe() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "id".to_string());
        kv.insert("state".to_string(), "proven".to_string());
        kv.insert("evidence".to_string(), "e".to_string());
        kv.insert("probe_kind".to_string(), "bad".to_string());
        // deterministic check: bad probe -> error 2 (probe::from_kv fails)
        let res = cmd_assert(&kv);
        assert_eq!(res, ExitCode::from(2), "bad probe should error 2");
    }

    #[test]
    fn test_assert_adversarial_extra_fields() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "id".to_string());
        kv.insert("state".to_string(), "proven".to_string());
        kv.insert("evidence".to_string(), "e".to_string());
        kv.insert("extra".to_string(), "payload".to_string());
        // deterministic check: extra fields ignored, should succeed if claim exists
        let res = cmd_assert(&kv);
        assert_eq!(res, ExitCode::from(0), "extra fields should be ignored");
    }
}
