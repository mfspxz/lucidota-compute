# Burn execution exec-cf54d911c026

- ts: 2026-10-08T21:07:07Z
- lane: nvidia
- task_id: task-e218180d8777
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for file_for in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 827134ee1566959f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 38770
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-cf54d911c026"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-cf54d911c026.txt

## Output excerpt

#[cfg(test)]
mod tests_file_for {
    use super::{file_for, StoreError, canon_dir};
    use std::path::PathBuf;

    #[test]
    fn file_for_constitution_success() {
        // happy path: known kind "constitution"
        let path = file_for("constitution").expect("constitution kind should be known");
        assert!(path.starts_with(canon_dir()));
        assert_eq!(path.file_name().unwrap().to_string_lossy(), "constitution");
    }

    #[test]
    fn file_for_contracts_success() {
        // happy path: known kind "contracts"
        let path = file_for("contracts").expect("contracts kind should be known");
        assert!(path.starts_with(canon_dir()));
        assert_eq!(path.file_name().unwrap().to_string_lossy(), "contracts");
    }

    #[test]
    fn file_for_boundary_long_input() {
        // boundary: very long kind string should not panic, just return unknown kind error
        let long_kind = "a".repeat(10_000);
        match file_for(&long_kind) {
            Err(StoreError::Semantic(msg)) => {
                assert!(msg.contains(&long_kind));
            }
            other => panic!("expected Semantic error, got {:?}", other),
        }
    }

    #[test]
    fn file_for_error_unknown_kind_semantic() {
        // error path: unknown kind yields Semantic error
        let err = file_for("nonexistent").unwrap_err();
        match err {
            StoreError::Semantic(msg) => {
                assert!(msg.contains("nonexistent"));
            }
            other => panic!("expected Semantic, got {:?}", other),
        }
    }

    #[test]
    fn file_for_error_unknown_kind_with_unicode() {
        // error path: unknown kind containing unicode
        let err = file_for("😀").unwrap_err();
        match err {
            StoreError
