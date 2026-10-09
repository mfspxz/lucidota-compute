# Burn execution exec-1ed513d5e2e7

- ts: 2026-10-08T20:40:37Z
- lane: nvidia
- task_id: task-b3eed905f529
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for canon_dir in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b1e1c3ea54725e44
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16393
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1ed513d5e2e7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1ed513d5e2e7.txt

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
    fn test_canon_dir_non_utf8_env() {
        let mut bad = OsString::new();
        bad.push(&[0xFF as u8][..]);
        env::set_var("CANON_DIR", &bad);
        assert_eq!(canon_dir(), PathBuf::from("/home/hatch/workspace/canon"));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_canon_dir_long_value() {
        let long = "a".repeat(10_000);
        env::set_var("CANON_DIR", &long);
        assert_eq!(canon_dir(), PathBuf::from(long));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_canon_dir_adversarial_hostile_caller() {
        // Hostile caller may attempt to inject tricky paths; ensure no panic.
        env::set_var("CANON_DIR", "/home/../etc/passwd\\0invalid");
        let _ = canon_dir(); // should not panic
        env::remove_var("CANON_DIR");
    }
}
