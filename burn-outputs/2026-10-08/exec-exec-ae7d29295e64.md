# Burn execution exec-ae7d29295e64

- ts: 2026-10-08T20:13:41Z
- lane: nvidia
- task_id: task-5ec74816b5f6
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for file_for in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 79858c6d8f3f989c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20956
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ae7d29295e64"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ae7d29295e64.txt

## Output excerpt

#[cfg(test)]
mod tests_file_for {
    use super::super::store::{file_for, StoreError, KINDS, canon_dir};

    /// Retrieve a known kind from KINDS; panics if KINDS is empty.
    fn known_kind() -> &'static str {
        KINDS
            .first()
            .expect("KINDS must contain at least one entry")
            .0
    }

    #[test]
    fn test_file_for_known_kind_returns_correct_path() {
        let kind = known_kind();
        let path = file_for(kind).expect("should succeed for a known kind");

        let expected_fname = KINDS
            .iter()
            .find(|(k, _)| *k == kind)
            .map(|(_, f)| *f)
            .expect("kind must be present in KINDS");

        assert_eq!(path.file_name().unwrap(), expected_fname);
        assert_eq!(path.parent().unwrap(), canon_dir().as_path());
    }

    #[test]
    fn test_file_for_path_parent_is_canon_dir() {
        let kind = known_kind();
        let path = file_for(kind).expect("should succeed");
        assert_eq!(path.parent().unwrap(), canon_dir().as_path());
    }

    #[test]
    fn test_file_for_is_idempotent() {
        let kind = known_kind();
        let p1 = file_for(kind).expect("should succeed");
        let p2 = file_for(kind).expect("should succeed");
        assert_eq!(p1, p2);
    }

    #[test]
    fn test_file_for_unknown_kind_yields_semantic_error() {
        let kind = "___unknown_kind___";
        let err = file_for(kind).unwrap_err();
        match err {
            StoreError::Semantic(msg) => {
                assert!(msg.contains("unknown record kind"));
                assert!(msg.contains(kind));
            }
            other => panic!("expected Semantic error, got {:?}", other),
        }
    }

    #[test]
    fn test_file_for_unknown_kind_message_matches_expected() {
        let kind = "xyz";
        let err = file_for(kind).unwrap_err();
        if let StoreError::Semantic(msg) = err {
            let expected = format!("unknown record kind {:?}", kind);
            assert_eq!(msg, expected);
        } else {
            panic!("expected Semantic error");
        }
    }

    #[test]
    fn test_file_for_adversarial_long_input_does_not_panic() {
        let kind = "a".repeat(10_000);
        let err = file_for(kind).unwrap_err();
        match err {
            StoreError::Semantic(msg) => {
                // Ensure we got a semantic error and no panic occurred.
                assert!(msg.contains("unknown record kind"));
            }
            other => panic!("expected Semantic error, got {:?}", other),
        }
    }
}
