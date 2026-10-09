# Burn execution exec-f5e4a5e31804

- ts: 2026-10-08T21:03:31Z
- lane: nvidia
- task_id: task-66365eba9846
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for file_for in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 74b0e94c31470571
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20744
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f5e4a5e31804"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f5e4a5e31804.txt

## Output excerpt

#[cfg(test)]
mod tests_file_for {
    use super::{file_for, KINDS, canon_dir, StoreError};

    #[test]
    fn test_file_for_known_kind_constitution() {
        let expected = KINDS
            .iter()
            .find(|(k, _)| *k == "constitution")
            .map(|(_, f)| canon_dir().join(f))
            .expect("constitution kind should exist in KINDS");
        assert_eq!(file_for("constitution").unwrap(), expected);
    }

    #[test]
    fn test_file_for_known_kind_contracts() {
        let expected = KINDS
            .iter()
            .find(|(k, _)| *k == "contracts")
            .map(|(_, f)| canon_dir().join(f))
            .expect("contracts kind should exist in KINDS");
        assert_eq!(file_for("contracts").unwrap(), expected);
    }

    #[test]
    fn test_file_for_boundary_empty_kind() {
        assert!(matches!(file_for(""), Err(StoreError::Semantic(_))));
    }

    #[test]
    fn test_file_for_unknown_kind() {
        let err = file_for("nonexistent").unwrap_err();
        if let StoreError::Semantic(msg) = err {
            assert!(msg.contains("unknown record kind"));
        } else {
            panic!("expected Semantic error, got {:?}", err);
        }
    }

    #[test]
    fn test_file_for_kind_with_whitespace() {
        let err = file_for(" constitution ").unwrap_err();
        if let StoreError::Semantic(msg) = err {
            assert!(msg.contains("unknown record kind"));
        } else {
            panic!("expected Semantic error, got {:?}", err);
        }
    }

    #[test]
    fn test_file_for_adversarial_long_input() {
        let long_kind = "a".repeat(10_000);
        let err = file_for(&long_kind).unwrap_err();
        if let StoreError::Semantic(msg) = err {
            assert!(msg.contains("unknown record kind"));
        } else {
            panic!("expected Semantic error, got {:?}", err);
        }
    }
}
