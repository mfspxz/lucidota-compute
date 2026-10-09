# Burn execution exec-a568e8b594ac

- ts: 2026-10-08T20:38:48Z
- lane: nvidia
- task_id: task-1ccf600afcf4
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for sig_key_path in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 19a6e46ebfd506c5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13142
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a568e8b594ac"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a568e8b594ac.txt

## Output excerpt

#[cfg(test)]
mod tests_sig_key_path {
    use super::sig_key_path;
    use std::env;

    #[test]
    fn test_env_var_set_nonempty() {
        env::set_var("PL_SIG_KEY", "/custom/path/key");
        let p = sig_key_path();
        assert_eq!(p, std::path::PathBuf::from("/custom/path/key"));
        env::remove_var("PL_SIG_KEY");
    }

    #[test]
    fn test_path_contains_spaces() {
        env::set_var("PL_SIG_KEY", "/path with spaces/key");
        let p = sig_key_path();
        assert_eq!(p, std::path::PathBuf::from("/path with spaces/key"));
        env::remove_var("PL_SIG_KEY");
    }

    #[test]
    fn test_path_relative() {
        env::set_var("PL_SIG_KEY", "./relative/key");
        let p = sig_key_path();
        assert_eq!(p, std::path::PathBuf::from("./relative/key"));
        env::remove_var("PL_SIG_KEY");
    }

    #[test]
    fn test_env_var_set_empty_fallback() {
        env::set_var("PL_SIG_KEY", "");
        let p = sig_key_path();
        assert_eq!(p, std::path::PathBuf::from("/home/hatch/workspace/keys/PL_SIG_KEY"));
        env::remove_var("PL_SIG_KEY");
    }

    #[test]
    fn test_env_var_not_set_fallback() {
        env::remove_var("PL_SIG_KEY");
        let p = sig_key_path();
        assert_eq!(p, std::path::PathBuf::from("/home/hatch/workspace/keys/PL_SIG_KEY"));
    }

    #[test]
    fn test_adversarial_long_env_var() {
        let long = "a".repeat(10_000);
        env::set_var("PL_SIG_KEY", &long);
        let p = sig_key_path();
        assert_eq!(p, std::path::PathBuf::from(long));
        env::remove_var("PL_SIG_KEY");
    }
}
