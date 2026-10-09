# Burn execution exec-7a05399a0cc5

- ts: 2026-10-08T20:22:40Z
- lane: nvidia
- task_id: task-ce6271c5148f
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for sig_key_path in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 175603b506cb7a2c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13852
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-7a05399a0cc5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7a05399a0cc5.txt

## Output excerpt

#[cfg(test)]
mod tests_sig_key_path {
    use super::sig_key_path;
    use std::env;
    use std::path::PathBuf;

    #[test]
    fn test_default_when_unset() {
        env::remove_var("PL_SIG_KEY");
        let p = sig_key_path();
        assert_eq!(p, PathBuf::from("/home/hatch/workspace/keys/PL_SIG_KEY"));
    }

    #[test]
    fn test_env_set_nonempty() {
        env::set_var("PL_SIG_KEY", "/custom/path/key");
        let p = sig_key_path();
        assert_eq!(p, PathBuf::from("/custom/path/key"));
        env::remove_var("PL_SIG_KEY");
    }

    #[test]
    fn test_env_set_empty_string_fallback() {
        env::set_var("PL_SIG_KEY", "");
        let p = sig_key_path();
        assert_eq!(p, PathBuf::from("/home/hatch/workspace/keys/PL_SIG_KEY"));
        env::remove_var("PL_SIG_KEY");
    }

    #[test]
    fn test_env_var_whitespace_only() {
        env::set_var("PL_SIG_KEY", "   ");
        let p = sig_key_path();
        assert_eq!(p, PathBuf::from("   "));
        env::remove_var("PL_SIG_KEY");
    }

    #[test]
    fn test_env_var_extremely_long() {
        let long = format!("/{}/key", "x".repeat(8190));
        env::set_var("PL_SIG_KEY", &long);
        let p = sig_key_path();
        assert_eq!(p, PathBuf::from(&long));
        env::remove_var("PL_SIG_KEY");
    }

    #[test]
    fn test_adversarial_unicode_and_path_traversal() {
        env::set_var("PL_SIG_KEY", "🔑/../secret/key");
        let p = sig_key_path();
        assert_eq!(p, PathBuf::from("🔑/../secret/key"));
        env::remove_var("PL_SIG_KEY");
    }
}
