# Burn execution exec-b3d732b99f51

- ts: 2026-10-08T20:21:18Z
- lane: nvidia
- task_id: task-63774bf741d4
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for canon_dir in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c0b4fe1333e8a9c2
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19981
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b3d732b99f51"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b3d732b99f51.txt

## Output excerpt

#[cfg(test)]
mod tests_canon_dir {
    use super::canon_dir;
    use std::env;
    use std::ffi::OsString;

    #[test]
    fn test_default_when_unset() {
        env::remove_var("CANON_DIR");
        assert_eq!(canon_dir(), std::path::PathBuf::from("/home/hatch/workspace/canon"));
    }

    #[test]
    fn test_custom_path() {
        env::set_var("CANON_DIR", "/tmp/mycanon");
        assert_eq!(canon_dir(), std::path::PathBuf::from("/tmp/mycanon"));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_empty_string_env() {
        env::set_var("CANON_DIR", "");
        assert_eq!(canon_dir(), std::path::PathBuf::from(""));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_non_unicode_env_fallback() {
        // Set environment variable to invalid UTF-8 (0xFF 0xFE)
        let invalid = OsString::from_vec(vec![0xff, 0xfe]);
        env::set_var("CANON_DIR", &invalid);
        // env::var returns Err(NotUnicode) => fallback to default
        assert_eq!(canon_dir(), std::path::PathBuf::from("/home/hatch/workspace/canon"));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_hostile_path_traversal() {
        env::set_var("CANON_DIR", "../../../etc/passwd");
        assert_eq!(canon_dir(), std::path::PathBuf::from("../../../etc/passwd"));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_relative_path_with_dot() {
        env::set_var("CANON_DIR", "./canon_data");
        assert_eq!(canon_dir(), std::path::PathBuf::from("./canon_data"));
        env::remove_var("CANON_DIR");
    }
}
