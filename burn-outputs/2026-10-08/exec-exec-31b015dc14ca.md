# Burn execution exec-31b015dc14ca

- ts: 2026-10-08T21:00:12Z
- lane: nvidia
- task_id: task-e4d0e2cf3b54
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for canon_dir in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5b121068ea3990c1
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20477
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-31b015dc14ca"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-31b015dc14ca.txt

## Output excerpt

#[cfg(test)]
mod tests_canon_dir {
    use super::*;
    use std::env;
    use std::path::PathBuf;

    #[test]
    fn test_canon_dir_default() {
        env::remove_var("CANON_DIR");
        assert_eq!(canon_dir(), PathBuf::from("/home/hatch/workspace/canon"));
    }

    #[test]
    fn test_canon_dir_set_absolute() {
        env::set_var("CANON_DIR", "/tmp/mycanon");
        assert_eq!(canon_dir(), PathBuf::from("/tmp/mycanon"));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_canon_dir_set_relative() {
        env::set_var("CANON_DIR", "./relative");
        assert_eq!(canon_dir(), PathBuf::from("./relative"));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_canon_dir_empty_env() {
        env::set_var("CANON_DIR", "");
        assert_eq!(canon_dir(), PathBuf::from(""));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_canon_dir_invalid_utf8_fallback() {
        #[cfg(unix)]
        {
            use std::ffi::OsString;
            use std::os::unix::ffi::OsStringExt;
            let mut bytes = vec![b'f', b'o', b'o'];
            bytes.push(0xFF); // invalid UTF-8
            let os_val = OsString::from_vec(bytes);
            env::set_var("CANON_DIR", &os_val);
            assert_eq!(canon_dir(), PathBuf::from("/home/hatch/workspace/canon"));
            env::remove_var("CANON_DIR");
        }
        #[cfg(not(unix))]
        {
            env::set_var("CANON_DIR", "😀");
            assert_eq!(canon_dir(), PathBuf::from("😀"));
            env::remove_var("CANON_DIR");
        }
    }

    #[test]
    fn test_canon_dir_hostile_long_path() {
        let long = "a".repeat(10_000);
        env::set_var("CANON_DIR", &long);
        assert_eq!(canon_dir(), PathBuf::from(long));
        env::remove_var("CANON_DIR");
    }
}
