# Burn execution exec-db4154a97d49

- ts: 2026-10-08T21:08:19Z
- lane: nvidia
- task_id: task-8b0bb1da8fc6
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for sig_key_path in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3d1148c439413716
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24557
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-db4154a97d49"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-db4154a97d49.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_sig_key_path {
    use super::{sig_key_path, read_key};
    use std::env;
    use std::fs;
    use std::path::PathBuf;

    const DEFAULT_KEY_PATH: &str = "/home/hatch/workspace/keys/PL_SIG_KEY";

    #[test]
    fn env_var_set_nonempty_returns_custom_path() {
        env::set_var("PL_SIG_KEY", "/tmp/custom.key");
        assert_eq!(sig_key_path(), PathBuf::from("/tmp/custom.key"));
        env::remove_var("PL_SIG_KEY");
    }

    #[test]
    fn env_var_empty_returns_default_path() {
        env::set_var("PL_SIG_KEY", "");
        assert_eq!(sig_key_path(), PathBuf::from(DEFAULT_KEY_PATH));
        env::remove_var("PL_SIG_KEY");
    }

    #[test]
    fn env_var_unset_returns_default_path() {
        env::remove_var("PL_SIG_KEY");
        assert_eq!(sig_key_path(), PathBuf::from(DEFAULT_KEY_PATH));
    }

    #[test]
    fn read_key_err_when_file_missing() {
        let fake_path = "/tmp/nonexistent_key_XXXXXX";
        env::set_var("PL_SIG_KEY", fake_path);
        let res = read_key();
        assert!(res.is_err());
        let err = res.unwrap_err();
        assert!(err.contains("authority key unavailable"));
        env::remove_var("PL_SIG_KEY");
    }

    #[test]
    fn read_key_err_when_file_malformed() {
        use std::io::Write;
        let tmp = env::temp_dir().join("malformed_key");
        {
            let mut f = fs::File::create(&tmp).expect("create temp file");
            writeln!(f, "deadbeef").expect("write bad hex"); // not 64 hex chars
        }
        env::set_var("PL_SIG_KEY", tmp.to_str().unwrap());
        let res = read_key();
        assert!(res.is_err());
        let err = res.unwrap_err();
        assert!(err.contains("authority key malformed"));
        env::remove_var("PL_SIG_KEY");
        let _ = fs::remove_file(tmp);
    }

    #[test]
    fn adversarial_env_var_extremely_long_path_does_not_panic() {
        let long = "a/".repeat(10_000) + "key";
        env::set_var("PL_SIG_KEY", &long);
        // Should not panic; just return the path we set.
        let path = sig_key_path();
        assert_eq!(path, PathBuf::from(long));
        env::remove_var("PL_SIG_KEY");
    }
}
```
