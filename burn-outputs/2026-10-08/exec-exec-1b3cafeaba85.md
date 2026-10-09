# Burn execution exec-1b3cafeaba85

- ts: 2026-10-08T21:10:11Z
- lane: nvidia
- task_id: task-32123dc692ad
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for canon_dir in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: db8b3734eccc1f32
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 28612
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1b3cafeaba85"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1b3cafeaba85.txt

## Output excerpt

#[cfg(test)]
mod tests_canon_dir {
    use super::canon_dir;
    use std::env;
    use std::path::PathBuf;
    use std::ffi::OsString;

    #[test]
    fn test_default_when_unset() {
        env::remove_var("CANON_DIR");
        assert_eq!(canon_dir(), PathBuf::from("/home/hatch/workspace/canon"));
    }

    #[test]
    fn test_happy_path_set() {
        env::set_var("CANON_DIR", "/tmp/mycanon");
        assert_eq!(canon_dir(), PathBuf::from("/tmp/mycanon"));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_boundary_empty_string() {
        env::set_var("CANON_DIR", "");
        assert_eq!(canon_dir(), PathBuf::from(""));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_error_path_non_utf8_fallback() {
        let non_utf8 = OsString::from_vec(vec![0x66, 0x6f, 0x6f, 0x80]); // "foo"+invalid byte
        env::set_var("CANON_DIR", &non_utf8);
        assert_eq!(canon_dir(), PathBuf::from("/home/hatch/workspace/canon"));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_error_path_extremely_long() {
        let long = "/".repeat(4096);
        env::set_var("CANON_DIR", &long);
        assert_eq!(canon_dir(), PathBuf::from(long));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_adversarial_hostile_input() {
        env::set_var("CANON_DIR", "./../etc/passwd\\0"); // contains a nul byte via OsString
        // The nul byte makes the var non‑UTF8, so fallback to default.
        assert_eq!(canon_dir(), PathBuf::from("/home/hatch/workspace/canon"));
        env::remove_var("CANON_DIR");
    }
}
