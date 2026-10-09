# Burn execution exec-e168d0ba2a98

- ts: 2026-10-08T20:21:14Z
- lane: nvidia
- task_id: task-12740f276150
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for file_for in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3dfe044eb21e6e6b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13771
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e168d0ba2a98"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e168d0ba2a98.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_file_for {
    use super::*;
    use std::path::{PathBuf, OsStr};

    #[test]
    fn file_for_constitution_returns_correct_path() {
        let expected = "constitution.json";
        let path = file_for("constitution").expect("should succeed");
        assert_eq!(path.file_name().unwrap(), OsStr::new(expected));
        assert!(path.starts_with(canon_dir()));
    }

    #[test]
    fn file_for_contracts_returns_correct_path() {
        let expected = "contracts.json";
        let path = file_for("contracts").expect("should succeed");
        assert_eq!(path.file_name().unwrap(), OsStr::new(expected));
        assert!(path.starts_with(canon_dir()));
    }

    #[test]
    fn file_for_principles_returns_correct_path() {
        let expected = "principles.json";
        let path = file_for("principles").expect("should succeed");
        assert_eq!(path.file_name().unwrap(), OsStr::new(expected));
        assert!(path.starts_with(canon_dir()));
    }

    #[test]
    fn file_for_unknown_kind_returns_err() {
        let err = file_for("nonexistent").expect_err("should fail");
        match err {
            StoreError::Semantic(msg) => assert!(msg.contains("unknown record kind")),
            other => panic!("unexpected error: {:?}", other),
        }
    }

    #[test]
    fn file_for_boundary_long_string() {
        let long_kind = "a".repeat(10_000);
        let err = file_for(&long_kind).expect_err("should fail for unknown kind");
        match err {
            StoreError::Semantic(msg) => assert!(msg.contains("unknown record kind")),
            other => panic!("unexpected error: {:?}", other),
        }
    }

    #[test]
    fn file_for_adversarial_with_slash() {
        let err = file_for("evil/path").expect_err("should fail");
        match err {
            StoreError::Semantic(msg) => assert!(msg.contains("unknown record kind")),
            other => panic!("unexpected error: {:?}", other),
        }
    }
}
```
