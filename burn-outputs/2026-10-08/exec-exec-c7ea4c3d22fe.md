# Burn execution exec-c7ea4c3d22fe

- ts: 2026-10-08T20:34:13Z
- lane: nvidia
- task_id: task-4b913395c18d
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for file_for in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 40adf98b90037b00
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18810
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c7ea4c3d22fe"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c7ea4c3d22fe.txt

## Output excerpt

[Reasoning: need tests for file_for covering happy, boundary, error, adversarial. Use KINDS iteration, check paths, error messages, long input.]

#[cfg(test)]
mod tests_file_for {
    use super::*;
    use std::path::PathBuf;

    #[test]
    fn file_for_known_kind() {
        for &(kind, filename) in KINDS.iter() {
            let expected = canon_dir().join(filename);
            assert_eq!(file_for(kind).unwrap(), expected);
        }
    }

    #[test]
    fn file_for_boundary_empty_string() {
        assert!(file_for("").is_err());
    }

    #[test]
    fn file_for_boundary_whitespace() {
        assert!(file_for(" ").is_err());
    }

    #[test]
    fn file_for_unknown_kind_error() {
        let err = file_for("nonexistent").unwrap_err();
        if let StoreError::Semantic(msg) = err {
            assert!(msg.contains("unknown record kind"));
        } else {
            panic!("expected Semantic error, got {:?}", err);
        }
    }

    #[test]
    fn file_for_error_message_includes_kind() {
        let err = file_for("unknown").unwrap_err();
        if let StoreError::Semantic(msg) = err {
            assert!(msg.contains("\"unknown\""));
        } else {
            panic!("expected Semantic error");
        }
    }

    #[test]
    fn file_for_adversarial_long_input() {
        let huge = "a".repeat(10_000);
        assert!(file_for(&huge).is_err());
    }
}
