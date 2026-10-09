# Burn execution exec-667b4b6a682a

- ts: 2026-10-08T20:26:01Z
- lane: nvidia
- task_id: task-ad9e02c156fa
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for sig_key_path in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6ab6c54e343c1718
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21197
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-667b4b6a682a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-667b4b6a682a.txt

## Output excerpt

#[cfg(test)]
mod tests_sig_key_path {
    use super::*;
    use std::env;
    use std::path::PathBuf;

    #[test]
    fn test_env_set_nonempty_returns_custom_path() {
        let test_path = "/tmp/custom_key";
        env::set_var("PL_SIG_KEY", test_path);
        let p = sig_key_path();
        assert_eq!(p, PathBuf::from(test_path));
        env::remove_var("PL_SIG_KEY");
    }
    // Deterministic CI check: set PL_SIG_KEY to a known temp path and assert equality.

    #[test]
    fn test_env_set_empty_uses_default() {
        env::set_var("PL_SIG_KEY", "");
        let p = sig_key_path();
        let default = PathBuf::from("/home/hatch/workspace/keys/PL_SIG_KEY");
        assert_eq!(p, default);
        env::remove_var("PL_SIG_KEY");
    }
    // Deterministic CI check: set PL_SIG_KEY to empty string and verify fallback to hardcoded default.

    #[test]
    fn test_env_unset_uses_default() {
        env::remove_var("PL_SIG_KEY");
        let p = sig_key_path();
        let default = PathBuf::from("/home/hatch/workspace/keys/PL_SIG_KEY");
        assert_eq!(p, default);
    }
    // Deterministic CI check: ensure PL_SIG_KEY is unset and path equals default.

    #[test]
    fn test_env_var_with_leading_tilde_returns_path_as_is() {
        env::set_var("PL_SIG_KEY", "~/mykey");
        let p = sig_key_path();
        assert_eq!(p, PathBuf::from("~/mykey"));
        env::remove_var("PL_SIG_KEY");
    }
    // Deterministic CI check: setting PL_SIG_KEY to a string with tilde yields PathBuf unchanged (no expansion).

    #[test]
    fn test_env_var_with_whitespace_preserved() {
        env::set_var("PL_SIG_KEY", " /path/with spaces ");
        let p = sig_key_path();
        assert_eq!(p, PathBuf::from(" /path/with spaces "));
        env::remove_var("PL_SIG_KEY");
    }
    // Deterministic CI check: whitespace in env var is preserved in returned PathBuf.

    #[test]
    fn test_adversarial_env_var_with_many_parent_dirs() {
        let hostile = std::iter::repeat("../").take(1000).collect::<String>();
        env::set_var("PL_SIG_KEY", &hostile);
        let p = sig_key_path();
        assert_eq!(p, PathBuf::from(hostile));
        env::remove_var("PL_SIG_KEY");
    }
    // Deterministic CI check: even with extremely long or hostile path, function returns it verbatim without panic or modification.
}
