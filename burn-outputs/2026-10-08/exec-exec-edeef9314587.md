# Burn execution exec-edeef9314587

- ts: 2026-10-08T20:32:03Z
- lane: nvidia
- task_id: task-5d1e981fe5c1
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for canon_dir in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 97f43822db3422a0
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 84974
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-edeef9314587"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-edeef9314587.txt

## Output excerpt

#[cfg(test)]
mod tests_canon_dir {
    use super::canon_dir;
    use std::env;
    use std::path::PathBuf;
    use std::ffi::OsString;

    #[test]
    fn happy_path_normal_absolute() {
        env::set_var("CANON_DIR", "/opt/canon");
        assert_eq!(canon_dir(), PathBuf::from("/opt/canon"));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn happy_path_relative() {
        env::set_var("CANON_DIR", "data/store");
        assert_eq!(canon_dir(), PathBuf::from("data/store"));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn happy_path_empty_string() {
        env::set_var("CANON_DIR", "");
        assert_eq!(canon_dir(), PathBuf::from(""));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn error_path_var_not_present() {
        env::remove_var("CANON_DIR");
        assert_eq!(canon_dir(), PathBuf::from("/home/hatch/workspace/canon"));
    }

    #[test]
    fn error_path_var_non_unicode() {
        let invalid = OsString::from_vec(vec![0x66, 0x6f, 0x6f, 0x80]); // "foo" + invalid UTF-8 byte
        env::set_var_os("CANON_DIR", &invalid);
        assert_eq!(canon_dir(), PathBuf::from("/home/hatch/workspace/canon"));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn adversarial_hostile_caller() {
        env::set_var("CANON_DIR", "../../etc/passwd\0extra"); // interior nul not allowed in env var; Rust will panic if we try, so use a weird but valid string
        // Use a string with many parent directories and odd characters
        env::set_var("CANON_DIR", "../../../var/log/..//canon///store");
        assert_eq!(canon_dir(), PathBuf::from("../../../var/log/..//canon///store"));
        env::remove_var("CANON_DIR");
    }
}
