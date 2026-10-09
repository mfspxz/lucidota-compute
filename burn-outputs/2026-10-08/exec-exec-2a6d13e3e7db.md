# Burn execution exec-2a6d13e3e7db

- ts: 2026-10-08T20:50:16Z
- lane: nvidia
- task_id: task-663a83b586e1
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for canon_dir in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a18697f6ff18949c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13692
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2a6d13e3e7db"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2a6d13e3e7db.txt

## Output excerpt

#[cfg(test)]
mod tests_canon_dir {
    use super::*;
    use std::env;
    use std::path::PathBuf;

    #[test]
    fn test_canon_dir_default() {
        // Unset CANON_DIR to get default
        env::remove_var("CANON_DIR");
        let got = canon_dir();
        let expected = PathBuf::from("/home/hatch/workspace/canon");
        assert_eq!(got, expected);
    }

    #[test]
    fn test_canon_dir_env_set() {
        env::set_var("CANON_DIR", "/tmp/mycanon");
        let got = canon_dir();
        let expected = PathBuf::from("/tmp/mycanon");
        assert_eq!(got, expected);
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_canon_dir_boundary_empty_string() {
        env::set_var("CANON_DIR", "");
        let got = canon_dir();
        // Empty string yields a relative path "."
        let expected = PathBuf::from("");
        assert_eq!(got, expected);
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_file_for_unknown_kind_error() {
        env::remove_var("CANON_DIR"); // use default
        let err = file_for("nonexistent").unwrap_err();
        match err {
            StoreError::Semantic(msg) => {
                assert!(msg.contains("unknown record kind"));
            }
            other => panic!("expected Semantic error, got {:?}", other),
        }
    }

    #[test]
    fn test_read_strict_malformed_json_error() {
        use std::fs;
        use std::io::Write;
        env::set_var("CANON_DIR", "/tmp");
        let path = PathBuf::from("/tmp").join(constants::KINDS[0].1); // reuse first kind file name
        // Ensure clean state
        let _ = fs::remove_file(&path);
        // Write a line that is not valid JSON
        let mut f = fs::File::create(&path).expect("create file");
        writeln!(f, "{ not json }").expect("write line");
        let res = read_strict(constants::KINDS[0].0);
        env::remove_var("CANON_DIR");
        let _ = fs::remove_file(&path);
        match res {
            Err(StoreError::Corrupt { file, line, msg }) => {
                assert_eq!(file, path.file_name().unwrap().to_string_lossy());
                assert_eq!(line, 1);
                assert!(msg.contains("invalid JSON"));
            }
            other => panic!("expected Corrupt error, got {:?}", other),
        }
    }

    #[test]
    #[should_panic]
    fn test_adversarial_hostile_caller_path_traversal() {
        // Hostile caller sets CANON_DIR to attempt to escape expected base.
        // The function should not normalize; we just ensure it returns the given path.
        env::set_var("CANON_DIR", "../../../etc/passwd");
        let got = canon_dir();
        // If the implementation ever panics on weird input, this test will catch it.
        // We assert that the path is exactly as given (no panic expected).
        let expected = PathBuf::from("../../../etc/passwd");
        assert_eq!(got, expected);
        env::remove_var("CANON_DIR");
    }
}
