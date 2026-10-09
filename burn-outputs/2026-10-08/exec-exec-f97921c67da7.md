# Burn execution exec-f97921c67da7

- ts: 2026-10-08T21:06:50Z
- lane: nvidia
- task_id: task-c44b950f7a07
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for canon_dir in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 257b530183dd6555
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23935
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f97921c67da7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f97921c67da7.txt

## Output excerpt

#[cfg(test)]
mod tests_canon_dir {
    use super::*;
    use std::env;
    use std::fs;

    #[test]
    fn canon_dir_env_set() {
        env::set_var("CANON_DIR", "/tmp/canon_test_dir");
        let res = canon_dir();
        env::remove_var("CANON_DIR");
        assert_eq!(res, PathBuf::from("/tmp/canon_test_dir"));
    }

    #[test]
    fn canon_dir_env_unset() {
        env::remove_var("CANON_DIR");
        let res = canon_dir();
        assert_eq!(res, PathBuf::from("/home/hatch/workspace/canon"));
    }

    #[test]
    fn canon_dir_boundary_empty_string() {
        env::set_var("CANON_DIR", "");
        let res = canon_dir();
        env::remove_var("CANON_DIR");
        assert_eq!(res, PathBuf::from(""));
    }

    #[test]
    fn file_for_unknown_kind_returns_error() {
        env::remove_var("CANON_DIR");
        let err = file_for("nonexistent").unwrap_err();
        match err {
            StoreError::Semantic(msg) => assert!(msg.contains("unknown record kind")),
            _ => panic!("expected Semantic error"),
        }
    }

    #[test]
    fn read_strict_malformed_json_is_corrupt() {
        env::remove_var("CANON_DIR");
        let path = file_for("constitution").expect("constitution kind must exist");
        fs::write(&path, "not json\n").expect("write test file");
        let res = read_strict("constitution");
        match res {
            Err(StoreError::Corrupt { ref file, line: 1, .. }) => {
                assert_eq!(file, path.file_name().unwrap().to_string_lossy());
            }
            other => panic!("expected Corrupt error, got {:?}", other),
        }
        let _ = fs::remove_file(&path);
    }

    #[test]
    fn adversarial_hostile_kind_path_traversal() {
        env::remove_var("CANON_DIR");
        let err = file_for("../../etc/passwd").unwrap_err();
        match err {
            StoreError::Semantic(msg) => assert!(msg.contains("unknown record kind")),
            _ => panic!("expected Semantic error"),
        }
    }
}
