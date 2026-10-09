# Burn execution exec-663c6da6d940

- ts: 2026-10-08T20:53:31Z
- lane: nvidia
- task_id: task-8458f181dce8
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for file_for in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: eb51b19c201b2f56
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12940
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-663c6da6d940"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-663c6da6d940.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_file_for {
    use super::*;
    use std::path::PathBuf;

    #[test]
    fn file_for_known_kind_constitution() {
        let path = file_for("constitution").expect("should succeed");
        let expected = canon_dir().join("constitution.json");
        assert_eq!(path, expected);
    }

    #[test]
    fn file_for_known_kind_contracts() {
        let path = file_for("contracts").expect("should succeed");
        let expected = canon_dir().join("contracts.json");
        assert_eq!(path, expected);
    }

    #[test]
    fn file_for_boundary_empty_string() {
        assert!(matches!(file_for(""), Err(StoreError::Semantic(_))));
    }

    #[test]
    fn file_for_boundary_whitespace() {
        assert!(matches!(file_for(" constitution "), Err(StoreError::Semantic(_))));
    }

    #[test]
    fn file_for_error_unknown_kind() {
        let err = file_for("nonexistent").unwrap_err();
        match err {
            StoreError::Semantic(msg) => assert!(msg.contains("unknown record kind")),
            _ => panic!("expected Semantic error"),
        }
    }

    #[test]
    fn file_for_adversarial_long_input() {
        let long = "a".repeat(10_000);
        assert!(matches!(file_for(&long), Err(StoreError::Semantic(_))));
    }
}
```
