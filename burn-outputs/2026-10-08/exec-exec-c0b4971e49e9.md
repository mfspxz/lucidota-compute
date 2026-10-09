# Burn execution exec-c0b4971e49e9

- ts: 2026-10-08T20:50:17Z
- lane: nvidia
- task_id: task-d3837de68d42
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for file_for in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f0dbd692cc8a1f80
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13835
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c0b4971e49e9"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c0b4971e49e9.txt

## Output excerpt

#[cfg(test)]
mod tests_file_for {
    use super::*;
    use std::path::PathBuf;

    #[test]
    fn file_for_returns_expected_path_for_first_kind() {
        if let Some((kind, filename)) = KINDS.first() {
            let path = file_for(kind).expect("known kind should succeed");
            let expected = canon_dir().join(filename);
            assert_eq!(path, expected);
        } else {
            panic!("KINDS must contain at least one entry");
        }
    }

    #[test]
    fn file_for_returns_expected_path_for_second_kind() {
        if KINDS.len() > 1 {
            let (kind, filename) = KINDS[1];
            let path = file_for(kind).expect("known kind should succeed");
            assert_eq!(path, canon_dir().join(filename));
        }
    }

    #[test]
    fn file_for_path_has_correct_filename() {
        // Pick any known kind and verify the resulting PathBuf ends with the mapped filename.
        if let Some((kind, filename)) = KINDS.get(0) {
            let path = file_for(kind).expect("should succeed");
            assert_eq!(path.file_name().unwrap().to_string_lossy(), filename);
        }
    }

    #[test]
    fn file_for_unknown_kind_yields_semantic_error() {
        match file_for("totally_unknown_kind") {
            Err(StoreError::Semantic(msg)) => {
                assert!(msg.contains("unknown record kind"));
            }
            other => panic!("expected Semantic error, got {:?}", other),
        }
    }

    #[test]
    fn file_for_empty_string_yields_semantic_error() {
        match file_for("") {
            Err(StoreError::Semantic(msg)) => {
                assert!(msg.contains("unknown record kind"));
            }
            other => panic!("expected Semantic error, got {:?}", other),
        }
    }

    #[test]
    fn file_for_adversarially_long_input_yields_semantic_error() {
        let overly_long = "x".repeat(10_000);
        match file_for(&overly_long) {
            Err(StoreError::Semantic(msg)) => {
                assert!(msg.contains("unknown record kind"));
            }
            other => panic!("expected Semantic error, got {:?}", other),
        }
    }
}
