# Burn execution exec-bec98036ad3a

- ts: 2026-10-08T21:10:03Z
- lane: nvidia
- task_id: task-3bf0030a40d8
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for file_for in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d1843b75c0ecf4c6
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17711
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-bec98036ad3a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-bec98036ad3a.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_file_for {
    use super::*;
    use crate::store::{file_for, StoreError, KINDS, canon_dir};
    use std::path::PathBuf;

    #[test]
    fn test_file_for_known_kinds() {
        for &(kind, ref filename) in KINDS.iter() {
            let path = file_for(kind).expect("should succeed for known kind");
            let expected = canon_dir().join(filename);
            assert_eq!(path, expected, "path mismatch for kind `{}`", kind);
        }
    }

    #[test]
    fn test_file_for_boundary_empty_string() {
        match file_for("") {
            Err(StoreError::Semantic(msg)) => {
                assert!(
                    msg.contains("unknown record kind"),
                    "error message should indicate unknown kind: {}",
                    msg
                );
            }
            other => panic!("expected Semantic error, got {:?}", other),
        }
    }

    #[test]
    fn test_file_for_boundary_very_long_kind() {
        let long = "a".repeat(1024);
        match file_for(&long) {
            Err(StoreError::Semantic(msg)) => {
                assert!(
                    msg.contains(&long),
                    "error message should contain the long kind: {}",
                    msg
                );
            }
            other => panic!("expected Semantic error, got {:?}", other),
        }
    }

    #[test]
    fn test_file_for_error_unknown_kind() {
        match file_for("nonexistent_kind") {
            Err(StoreError::Semantic(msg)) => {
                assert!(
                    msg.contains("nonexistent_kind"),
                    "error message should include the unknown kind: {}",
                    msg
                );
            }
            other => panic!("expected Semantic error, got {:?}", other),
        }
    }

    #[test]
    fn test_file_for_error_kind_with_path_separator() {
        match file_for("constitution/evil") {
            Err(StoreError::Semantic(msg)) => {
                assert!(
                    msg.contains("constitution/evil"),
                    "error message should include the supplied kind: {}",
                    msg
                );
            }
            other => panic!("expected Semantic error, got {:?}", other),
        }
    }

    #[test]
    fn test_file_for_adversarial_case_insensitivity() {
        // Assuming KINDS contains lower‑case entries only.
        match file_for("Constitution") {
            Err(StoreError::Semantic(msg)) => {
                assert!(
                    msg.contains("Constitution"),
                    "error message should reflect the exact input: {}",
                    msg
                );
            }
            other => panic!("expected Semantic error, got {:?}", other),
        }
    }
}
```
