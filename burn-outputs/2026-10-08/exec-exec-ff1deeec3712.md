# Burn execution exec-ff1deeec3712

- ts: 2026-10-08T21:20:33Z
- lane: nvidia
- task_id: task-8bde238effe2
- kind: testgen_rs (round 18)
- objective: generate 6 unit tests for canon_dir in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0ea1ef8c130cb857
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 61998
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ff1deeec3712"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ff1deeec3712.txt

## Output excerpt

#[cfg(test)]
mod tests_canon_dir {
    use super::*;
    use std::env;
    use std::ffi::OsString;
    use std::path::PathBuf;

    #[test]
    fn test_canon_dir_default() {
        env::remove_var("CANON_DIR");
        assert_eq!(canon_dir(), PathBuf::from("/home/hatch/workspace/canon"));
    }

    #[test]
    fn test_canon_dir_set() {
        env::set_var("CANON_DIR", "/tmp/mycanon");
        assert_eq!(canon_dir(), PathBuf::from("/tmp/mycanon"));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_canon_dir_empty_string() {
        env::set_var("CANON_DIR", "");
        assert_eq!(canon_dir(), PathBuf::from(""));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_canon_dir_invalid_unicode() {
        let mut bytes = Vec::new();
        bytes.push(0xff);
        let os = OsString::from_vec(bytes);
        env::set_var("CANON_DIR", &os);
        assert_eq!(canon_dir(), PathBuf::from("/home/hatch/workspace/canon"));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_canon_dir_nonexistent_path() {
        env::set_var("CANON_DIR", "/this/path/definitely/does/not/exist");
        assert_eq!(canon_dir(), PathBuf::from("/this/path/definitely/does/not/exist"));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_canon_dir_adversarial_path_traversal() {
        env::set_var("CANON_DIR", "../../../etc/passwd");
        assert_eq!(canon_dir(), PathBuf::from("../../../etc/passwd"));
        env::remove_var("CANON_DIR");
    }
}
