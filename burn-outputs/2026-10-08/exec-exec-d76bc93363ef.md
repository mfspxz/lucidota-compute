# Burn execution exec-d76bc93363ef

- ts: 2026-10-08T20:27:58Z
- lane: nvidia
- task_id: task-fe353478fb93
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for canon_dir in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a7fe57be3604d9c0
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 32742
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d76bc93363ef"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d76bc93363ef.txt

## Output excerpt

#[cfg(test)]
mod tests_canon_dir {
    use super::*;
    use std::env;
    use std::ffi::OsString;

    #[test]
    fn test_canon_dir_default() {
        env::remove_var("CANON_DIR");
        assert_eq!(canon_dir(), PathBuf::from("/home/hatch/workspace/canon"));
    }

    #[test]
    fn test_canon_dir_set_absolute() {
        env::set_var("CANON_DIR", "/tmp/test");
        assert_eq!(canon_dir(), PathBuf::from("/tmp/test"));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_canon_dir_set_relative_dot() {
        env::set_var("CANON_DIR", ".");
        assert_eq!(canon_dir(), PathBuf::from("."));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_canon_dir_env_invalid_utf8_fallback() {
        let non_utf8 = OsString::from_vec(vec![0x66, 0x6f, 0x6f, 0xff]);
        env::set_var_os("CANON_DIR", &non_utf8);
        assert_eq!(canon_dir(), PathBuf::from("/home/hatch/workspace/canon"));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_canon_dir_env_empty_string() {
        env::set_var("CANON_DIR", "");
        assert_eq!(canon_dir(), PathBuf::from(""));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_canon_dir_adversarial_path_traversal() {
        let hostile = std::iter::repeat("..").take(100).collect::<Vec<_>>().join("/");
        env::set_var("CANON_DIR", &hostile);
        assert_eq!(canon_dir(), PathBuf::from(hostile));
        env::remove_var("CANON_DIR");
    }
}
