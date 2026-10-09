# Burn execution exec-c77aed02d911

- ts: 2026-10-08T20:11:46Z
- lane: nvidia
- task_id: task-5e8a706742f0
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for sig_key_path in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7469debf7ce21ae4
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13515
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c77aed02d911"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c77aed02d911.txt

## Output excerpt

#[cfg(test)]
mod tests_sig_key_path {
    use super::sig_key_path;
    use std::env;
    use std::path::PathBuf;

    fn with_env<F>(key: &str, value: Option<&str>, mut f: F)
    where
        F: FnMut(),
    {
        let prev = env::var_os(key);
        match value {
            Some(v) => env::set_var(key, v),
            None => env::remove_var(key),
        }
        f();
        if let Some(prev) = prev {
            env::set_var(key, prev);
        } else {
            env::remove_var(key);
        }
    }

    #[test]
    fn test_default_when_unset() {
        with_env("PL_SIG_KEY", None, || {
            let p = sig_key_path();
            assert_eq!(p, PathBuf::from("/home/hatch/workspace/keys/PL_SIG_KEY"));
        });
    }

    #[test]
    fn test_happy_path_nonempty() {
        with_env("PL_SIG_KEY", Some("/custom/key/path"), || {
            let p = sig_key_path();
            assert_eq!(p, PathBuf::from("/custom/key/path"));
        });
    }

    #[test]
    fn test_boundary_empty_string() {
        with_env("PL_SIG_KEY", Some(""), || {
            let p = sig_key_path();
            assert_eq!(p, PathBuf::from("/home/hatch/workspace/keys/PL_SIG_KEY"));
        });
    }

    #[test]
    fn test_relative_path() {
        with_env("PL_SIG_KEY", Some("relative/path"), || {
            let p = sig_key_path();
            assert_eq!(p, PathBuf::from("relative/path"));
        });
    }

    #[test]
    fn test_path_with_special_chars() {
        with_env("PL_SIG_KEY", Some("./../weird//path///"), || {
            let p = sig_key_path();
            assert_eq!(p, PathBuf::from("./../weird//path///"));
        });
    }

    #[test]
    fn test_adversarial_long_env() {
        let long = "a".repeat(10_000);
        with_env("PL_SIG_KEY", Some(&long), || {
            let p = sig_key_path();
            assert_eq!(p, PathBuf::from(long));
        });
    }
}
