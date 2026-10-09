# Burn execution exec-89fd2db6f106

- ts: 2026-10-08T20:19:27Z
- lane: nvidia
- task_id: task-8204bdddd9d8
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for sig_key_path in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 74f6e7b8b3c05daf
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14007
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-89fd2db6f106"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-89fd2db6f106.txt

## Output excerpt

#[cfg(test)]
mod tests_sig_key_path {
    use super::*;
    use std::env;
    use std::path::PathBuf;

    fn with_env<F>(key: &str, value: Option<&str>, f: F)
    where
        F: FnOnce(),
    {
        let prev = env::var(key).ok();
        if let Some(v) = value {
            env::set_var(key, v);
        } else {
            env::remove_var(key);
        }
        let _ = f();
        if let Some(v) = prev {
            env::set_var(key, v);
        } else {
            env::remove_var(key);
        }
    }

    #[test]
    fn env_set_returns_custom_path() {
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
    fn env_empty_string_returns_default() {
        with_env("PL_SIG_KEY", Some(""), || {
            assert_eq!(sig_key_path(), PathBuf::from("/home/hatch/workspace/keys/PL_SIG_KEY"));
        });
    }

    #[test]
    fn env_relative_path() {
        with_env("PL_SIG_KEY", Some("./relative/key"), || {
            assert_eq!(sig_key_path(), PathBuf::from("./relative/key"));
        });
    }

    #[test]
    fn env_path_with_spaces() {
        with_env("PL_SIG_KEY", Some("/path with spaces/key"), || {
            assert_eq!(sig_key_path(), PathBuf::from("/path with spaces/key"));
        });
    }

    #[test]
    fn adversarial_long_env() {
        let long = "a".repeat(10_000);
        with_env("PL_SIG_KEY", Some(&long), || {
            let p = sig_key_path();
            assert_eq!(p, PathBuf::from(long));
            assert_eq!(p.as_os_str().len(), long.len());
        });
    }
}
