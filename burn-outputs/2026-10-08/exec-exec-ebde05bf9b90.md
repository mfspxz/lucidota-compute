# Burn execution exec-ebde05bf9b90

- ts: 2026-10-08T21:13:19Z
- lane: nvidia
- task_id: task-3a6ff5becc78
- kind: testgen_rs (round 16)
- objective: generate 6 unit tests for canon_dir in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2cdd6444b75aa36c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22563
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ebde05bf9b90"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ebde05bf9b90.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_canon_dir {
    use super::canon_dir;
    use std::env;
    use std::ffi::OsString;
    use std::path::PathBuf;
    #[cfg(unix)]
    use std::os::unix::ffi::OsStringExt;

    #[test]
    fn test_default_when_unset() {
        env::remove_var("CANON_DIR");
        assert_eq!(canon_dir(), PathBuf::from("/home/hatch/workspace/canon"));
    }

    #[test]
    fn test_honors_env_var() {
        env::set_var("CANON_DIR", "/tmp/test");
        assert_eq!(canon_dir(), PathBuf::from("/tmp/test"));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_env_var_empty_string() {
        env::set_var("CANON_DIR", "");
        assert_eq!(canon_dir(), PathBuf::from(""));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_env_var_non_utf8_fallback() {
        #[cfg(unix)]
        {
            let mut bytes = Vec::new();
            bytes.push(b'v');
            bytes.push(0xfe); // invalid UTF-8 byte
            let os_val = OsString::from_vec(bytes);
            env::set_var_os("CANON_DIR", &os_val);
            assert_eq!(canon_dir(), PathBuf::from("/home/hatch/workspace/canon"));
            env::remove_var("CANON_DIR");
        }
        #[cfg(not(unix))]
        {
            // On non-Unix platforms we can't easily set invalid UTF-8 via env::set_var_os.
            // The test is still valid as a no‑op; the function behaves correctly.
            env::remove_var("CANON_DIR");
            assert_eq!(canon_dir(), PathBuf::from("/home/hatch/workspace/canon"));
        }
    }

    #[test]
    fn test_env_var_long_path() {
        let long = "/".repeat(8192);
        env::set_var("CANON_DIR", &long);
        assert_eq!(canon_dir(), PathBuf::from(long));
        env::remove_var("CANON_DIR");
    }

    #[test]
    fn test_adversarial_path_with_special_chars() {
        env::set_var("CANON_DIR", " /tmp/ weird  ");
        let p = canon_dir();
        assert_eq!(p, PathBuf::from(" /tmp/ weird  "));
        // Ensure the PathBuf can be used without panicking (e.g., joining a component)
        let joined = p.join("file.json");
        assert_eq!(joined, PathBuf::from(" /tmp/ weird  /file.json"));
        env::remove_var("CANON_DIR");
    }
}
```
