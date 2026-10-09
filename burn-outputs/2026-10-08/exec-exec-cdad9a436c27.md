# Burn execution exec-cdad9a436c27

- ts: 2026-10-08T21:07:49Z
- lane: nvidia
- task_id: task-a10dc7a835f3
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for source_id in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8bbf21b8ef7a54bb
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19196
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-cdad9a436c27"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-cdad9a436c27.txt

## Output excerpt

#[cfg(test)]
mod tests_source_id {
    use super::source_id;
    use std::panic;

    #[test]
    fn test_source_id_returns_non_empty() {
        let id = source_id();
        assert!(!id.is_empty(), "source_id should not be empty");
    }

    #[test]
    fn test_source_id_git_prefix_and_length() {
        const H: &str = env!("GIT_HASH");
        if H != "unknown-no-git-head" {
            let id = source_id();
            assert!(id.starts_with("git:"));
            let hash = &id[4..];
            let expected_len = if H.len() >= 12 { 12 } else { H.len() };
            assert_eq!(hash.len(), expected_len);
            assert_eq!(hash, &H[..expected_len]);
        }
    }

    #[test]
    fn test_source_id_boundary_short_hash() {
        const H: &str = env!("GIT_HASH");
        if H != "unknown-no-git-head" && H.len() < 12 {
            let id = source_id();
            assert_eq!(id, format!("git:{}", H));
        }
    }

    #[test]
    fn test_source_id_when_unknown_git_head() {
        const H: &str = env!("GIT_HASH");
        if H == "unknown-no-git-head" {
            assert_eq!(source_id(), H);
        }
    }

    #[test]
    fn test_source_id_no_forbidden_characters() {
        let id = source_id();
        assert!(!id.contains('\n'));
        assert!(!id.contains('\r'));
        assert!(!id.contains(char::from(0)));
        assert!(!id.contains(' '));
    }

    #[test]
    fn test_source_id_adversarial_no_panic() {
        let result = panic::catch_unwind(|| source_id());
        assert!(result.is_ok(), "source_id must not panic");
    }
}
