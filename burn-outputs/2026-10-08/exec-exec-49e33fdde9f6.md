# Burn execution exec-49e33fdde9f6

- ts: 2026-10-08T20:55:03Z
- lane: nvidia
- task_id: task-ef2fb5482e79
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for sig_key_path in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2e8e99fca7d5d5b1
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18651
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-49e33fdde9f6"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-49e33fdde9f6.txt

## Output excerpt

#[cfg(test)]
mod tests_sig_key_path {
    use super::sig_key_path;
    use std::env;
    use std::path::PathBuf;

    #[test]
    fn happy_env_var_set_custom() {
        let custom = "/tmp/custom_key";
        env::set_var("PL_SIG_KEY", custom);
        assert_eq!(sig_key_path(), PathBuf::from(custom));
        env::remove_var("PL_SIG_KEY");
    }

    #[test]
    fn happy_env_var_unset_default() {
        env::remove_var("PL_SIG_KEY");
        let default = PathBuf::from("/home/hatch/workspace/keys/PL_SIG_KEY");
        assert_eq!(sig_key_path(), default);
    }

    #[test]
    fn happy_boundary_special_chars() {
        let special = r#"/tmp/key_@#$%^&*()_+"#;
        env::set_var("PL_SIG_KEY", special);
        assert_eq!(sig_key_path(), PathBuf::from(special));
        env::remove_var("PL_SIG_KEY");
    }

    #[test]
    fn error_env_var_empty_fallback() {
        env::set_var("PL_SIG_KEY", "");
        let default = PathBuf::from("/home/hatch/workspace/keys/PL_SIG_KEY");
        assert_eq!(sig_key_path(), default);
        env::remove_var("PL_SIG_KEY");
    }

    #[test]
    fn error_env_var_extremely_long() {
        let long = "x".repeat(50_000);
        env::set_var("PL_SIG_KEY", &long);
        assert_eq!(sig_key_path(), PathBuf::from(long));
        env::remove_var("PL_SIG_KEY");
    }

    #[test]
    fn adversarial_env_var_with_control_chars() {
        let hostile = "/tmp/key\x00\x0A\x09\x1F";
        env::set_var("PL_SIG_KEY", hostile);
        assert_eq!(sig_key_path(), PathBuf::from(hostile));
        env::remove_var("PL_SIG_KEY");
    }
}
