# Burn execution exec-3fcab175776c

- ts: 2026-10-08T20:47:08Z
- lane: nvidia
- task_id: task-7cc69b4f4cb4
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for file_for in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 10cbc85d91a5ad22
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18177
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3fcab175776c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3fcab175776c.txt

## Output excerpt

#[cfg(test)]
mod tests_file_for {
    use super::{file_for, StoreError, KINDS, canon_dir};
    use std::path::PathBuf;

    #[test]
    fn test_file_for_known_kind() {
        let kind = "constitution";
        let path = file_for(kind).expect("constitution should be a known kind");
        let expected = KINDS
            .iter()
            .find(|(k, _)| *k == kind)
            .map(|(_, f)| canon_dir().join(f))
            .expect("constitution entry in KINDS");
        assert_eq!(path, expected);
    }

    #[test]
    fn test_file_for_contracts_kind() {
        let kind = "contracts";
        let path = file_for(kind).expect("contracts should be a known kind");
        let expected = KINDS
            .iter()
            .find(|(k, _)| *k == kind)
            .map(|(_, f)| canon_dir().join(f))
            .expect("contracts entry in KINDS");
        assert_eq!(path, expected);
    }

    #[test]
    fn test_file_for_empty_kind_boundary() {
        let err = file_for("").expect_err("empty string should produce Semantic error");
        match err {
            StoreError::Semantic(msg) => assert!(msg.contains("unknown record kind")),
            _ => panic!("expected Semantic error for empty kind"),
        }
    }

    #[test]
    fn test_file_for_unknown_kind_error() {
        let err = file_for("totally_unknown").expect_err("unknown kind should error");
        match err {
            StoreError::Semantic(msg) => assert!(msg.contains("unknown record kind")),
            _ => panic!("expected Semantic error for unknown kind"),
        }
    }

    #[test]
    fn test_file_for_whitespace_kind_error() {
        let err = file_for(" constitution ").expect_err("whitespace-padded kind should error");
        match err {
            StoreError::Semantic(msg) => assert!(msg.contains("unknown record kind")),
            _ => panic!("expected Semantic error for padded kind"),
        }
    }

    #[test]
    fn test_file_for_adversarial_path_traversal() {
        let kind = "../../../etc/passwd";
        let err = file_for(kind).expect_err("adversarial kind should error");
        match err {
            StoreError::Semantic(msg) => assert!(msg.contains("unknown record kind")),
            _ => panic!("expected Semantic error for adversarial input"),
        }
    }
}
