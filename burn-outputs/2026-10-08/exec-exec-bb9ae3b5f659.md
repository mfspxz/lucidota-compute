# Burn execution exec-bb9ae3b5f659

- ts: 2026-10-08T21:00:10Z
- lane: nvidia
- task_id: task-22dac3f26968
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for file_for in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 50fc14f18f32851c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16808
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-bb9ae3b5f659"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-bb9ae3b5f659.txt

## Output excerpt

#[cfg(test)]
mod tests_file_for {
    use super::*;
    use std::path::PathBuf;

    #[test]
    fn file_for_known_kind_returns_correct_path() {
        let kind = "constitution";
        let expected = canon_dir().join("constitution.jsonl");
        assert_eq!(file_for(kind).unwrap(), expected);
    }

    #[test]
    fn file_for_all_defined_kinds() {
        for &(k, ref f) in KINDS.iter() {
            let path = file_for(k).expect(&format!("kind {} should be known", k));
            assert_eq!(path, canon_dir().join(f));
        }
    }

    #[test]
    fn file_for_empty_string_is_error() {
        let err = file_for("").unwrap_err();
        match err {
            StoreError::Semantic(msg) => {
                assert!(msg.contains("unknown record kind"));
            }
            _ => panic!("expected Semantic error"),
        }
    }

    #[test]
    fn file_for_unknown_kind_returns_semantic_error() {
        let err = file_for("totally_fake_kind").unwrap_err();
        match err {
            StoreError::Semantic(msg) => {
                assert!(msg.contains("unknown record kind"));
                assert!(msg.contains("totally_fake_kind"));
            }
            _ => panic!("expected Semantic error"),
        }
    }

    #[test]
    fn file_for_case_sensitivity() {
        let err = file_for("CONSTITUTION").unwrap_err();
        match err {
            StoreError::Semantic(msg) => {
                assert!(msg.contains("unknown record kind"));
                assert!(msg.contains("CONSTITUTION"));
            }
            _ => panic!("expected Semantic error"),
        }
    }

    #[test]
    fn file_for_resists_path_injection_via_kind() {
        let kind = "../../etc/passwd";
        let err = file_for(kind).unwrap_err();
        match err {
            StoreError::Semantic(msg) => {
                assert!(msg.contains("unknown record kind"));
                assert!(msg.contains(kind));
            }
            _ => panic!("expected Semantic error"),
        }
    }
}
