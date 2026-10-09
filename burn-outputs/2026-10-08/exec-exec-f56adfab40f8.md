# Burn execution exec-f56adfab40f8

- ts: 2026-10-08T20:32:34Z
- lane: nvidia
- task_id: task-5349bb512e3a
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for sig_key_path in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 33e4b0f56308d2b5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27315
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f56adfab40f8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f56adfab40f8.txt

## Output excerpt

#[cfg(test)]
mod tests_sig_key_path {
    use super::*;
    use std::env;
    use std::path::PathBuf;

    fn with_env<F>(key: &str, value: Option<&str>, mut f: F)
    where
        F: FnMut(),
    {
        match value {
            Some(v) => {
                env::set_var(key, v);
                f();
                env::remove_var(key);
            }
            None => {
                env::remove_var(key);
                f();
                env::remove_var(key);
            }
        }
    }

    #[test]
    fn test_env_set_nonempty_path() {
        with_env("PL_SIG_KEY", Some("/custom/key/path"), || {
            assert_eq!(sig_key_path(), PathBuf::from("/custom/key/path"));
        });
    }

    #[test]
    fn test_env_set_whitespace_path() {
        with_env("PL_SIG_KEY", Some("   "), || {
            assert_eq!(sig_key_path(), PathBuf::from("   "));
        });
    }

    #[test]
    fn test_env_set_relative_path() {
        with_env("PL_SIG_KEY", Some("keys/key"), || {
            assert_eq!(sig_key_path(), PathBuf::from("keys/key"));
        });
    }

    #[test]
    fn test_env_unset_returns_default() {
        with_env("PL_SIG_KEY", None, || {
            assert_eq!(
                sig_key_path(),
                PathBuf::from("/home/hatch/workspace/keys/PL_SIG_KEY")
            );
        });
    }

    #[test]
    fn test_env_set_empty_string_returns_default() {
        with_env("PL_SIG_KEY", Some(""), || {

