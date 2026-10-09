# Burn execution exec-79011eaa4473

- ts: 2026-10-08T20:42:09Z
- lane: nvidia
- task_id: task-15d2c4eb6370
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for sig_key_path in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 30f035c63288eeaa
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21112
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-79011eaa4473"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-79011eaa4473.txt

## Output excerpt

#[cfg(test)]
mod tests_sig_key_path {
    use super::*;
    use std::env;
    use std::fs;
    use std::io::Write;
    use std::path::{Path, PathBuf};

    fn with_env<F>(key: &str, value: Option<&str>, mut f: F)
    where
        F: FnMut(),
    {
        let prev = env::var(key).ok();
        match value {
            Some(v) => env::set_var(key, v),
            None => env::remove_var(key),
        }
        let _ = std::panic::catch_unwind(|| f());
        match prev {
            Some(v) => env::set_var(key, v),
            None => env::remove_var(key),
        }
    }

    #[test]
    fn env_set_non_empty_returns_custom() {
        with_env("PL_SIG_KEY", Some("/tmp/mykey"), || {
            assert_eq!(sig_key_path(), PathBuf::from("/tmp/mykey"));
        });
    }

    #[test]
    fn env_unset_returns_default() {
        with_env("PL_SIG_KEY", None, || {
            assert_eq!(sig_key_path(), PathBuf::from("/home/hatch/workspace/keys/PL_SIG_KEY"));
        });
    }

    #[test]
    fn env_empty_string_fallback() {
        with_env("PL_SIG_KEY", Some(""), || {
            assert_eq!(sig_key_path(), PathBuf::from("/home/hatch/workspace/keys/PL_SIG_KEY"));
        });
    }

    #[test]
    fn read_key_err_when_file_missing() {
        let tmp = env::temp_dir().join("nonexistent_key");
        with_env("PL_SIG_KEY", Some(tmp.to_str().unwrap()), || {
            let err = read_key().expect_err("expected error");
            assert!(err.contains("unavailable"));
        });
    }

    #[test]
    fn read_key_err_when_malformed_hex() {
        let tmp = env::temp_dir().join("badkey");
        {
            let mut f = fs::File::create(&tmp).unwrap();
            writeln!(f, "deadbeef").unwrap();
        }
        with_env("PL_SIG_KEY", Some(tmp.to_str().unwrap()), || {
            let err = read_key().expect_err("expected error");
            assert!(err.contains("malformed"));
        });
    }

    #[test]
    fn adversarial_large_env_var_does_not_panic() {
        let huge = "a".repeat(10_000);
        with_env("PL_SIG_KEY", Some(&huge), || {
            let path = sig_key_path();
            assert_eq!(path.as_os_str().to_string_lossy(), huge);
            let _ = path.to_str();
        });
    }
}
