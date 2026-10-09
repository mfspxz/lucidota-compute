# Burn execution exec-4a7300d0220a

- ts: 2026-10-08T20:27:37Z
- lane: nvidia
- task_id: task-ff79bf8b6e13
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for file_for in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 29a9338ebb44ecc8
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 10470
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4a7300d0220a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4a7300d0220a.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_file_for {
    use super::{file_for, StoreError};
    use std::path::{Path, PathBuf};

    fn canon_dir() -> PathBuf {
        super::canon_dir()
    }

    #[test]
    fn file_for_constitution_returns_expected_path() {
        let path = file_for("constitution").expect("constitution kind should be known");
        assert_eq!(path.file_name().unwrap(), std::ffi::OsStr::new("constitution.jsonl"));
        assert!(path.starts_with(canon_dir()));
    }

    #[test]
    fn file_for_contracts_returns_expected_path() {
        let path = file_for("contracts").expect("contracts kind should be known");
        assert_eq!(path.file_name().unwrap(), std::ffi::OsStr::new("contracts.jsonl"));
        assert!(path.starts_with(canon_dir()));
    }

    #[test]
    fn file_for_boundary_empty_kind_is_error() {
        match file_for("") {
            Err(StoreError::Semantic(msg)) => {
                assert!(msg.contains("unknown record kind"));
            }
            other => panic!("expected Semantic error, got {:?}", other),
        }
    }

    #[test]
    fn file_for_unknown_kind_is_error() {
        match file_for("totally-unknown-kind") {
            Err(StoreError::Semantic(msg)) => {
                assert!(msg.contains("unknown record kind"));
            }
            other => panic!("expected Semantic error, got {:?}", other),
        }
    }

    #[test]
    fn file_for_adversarial_long_string_is_error() {
        let long_kind = "a".repeat(10_000);
        match file_for(&long_kind) {
            Err(StoreError::Semantic(msg)) => {
                assert!(msg.contains("unknown record kind"));
            }
            other => panic!("expected Semantic error, got {:?}", other),
        }
    }

    #[test]
    fn file_for_adversarial_path_traversal_is_error() {
        // Even if the string looks like a path, lookup is exact against KINDS.
        match file_for("../etc/passwd") {
            Err(StoreError::Semantic(msg)) => {
                assert!(msg.contains("unknown record kind"));
            }
            other => panic!("expected Semantic error, got {:?}", other),
        }
    }
}
```
