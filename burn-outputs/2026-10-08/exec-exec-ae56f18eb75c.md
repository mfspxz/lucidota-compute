# Burn execution exec-ae56f18eb75c

- ts: 2026-10-08T21:03:19Z
- lane: nvidia
- task_id: task-506aad1124f3
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for canon_dir in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 88eda3d12466ccfd
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11411
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ae56f18eb75c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ae56f18eb75c.txt

## Output excerpt

#[cfg(test)]
mod tests_canon_dir {
    use super::*;
    use std::env;
    use std::path::PathBuf;

    #[test]
    fn canon_dir_uses_env_when_set() {
        env::set_var("CANON_DIR", "/tmp/mycanon");
        let p = canon_dir();
        assert_eq!(p, PathBuf::from("/tmp/mycanon"));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn canon_dir_default_when_unset() {
        env::remove_var("CANON_DIR");
        let p = canon_dir();
        assert_eq!(p, PathBuf::from("/home/hatch/workspace/canon"));
    }

    #[test]
    fn canon_dir_boundary_empty_string() {
        env::set_var("CANON_DIR", "");
        let p = canon_dir();
        assert_eq!(p, PathBuf::from(""));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn file_for_unknown_kind_returns_err() {
        env::remove_var("CANON_DIR");
        let err = file_for("nonexistent").unwrap_err();
        match err {
            StoreError::Semantic(msg) => {
                assert!(msg.contains("unknown record kind"));
            }
            _ => panic!("expected Semantic error"),
        }
    }

    #[test]
    fn file_for_known_kind_returns_path_under_canon_dir() {
        env::set_var("CANON_DIR", "/tmp/test");
        let path = file_for("constitution").expect("should succeed");
        assert!(path.starts_with(canon_dir()));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn adversarial_env_with_weird_chars() {
        env::set_var("CANON_DIR", "  /tmp/☃🚀  ");
        let p = canon_dir();
        assert_eq!(p, PathBuf::from("  /tmp/☃🚀  "));
        env::remove_var("CANON_DIR");
    }
}
