# Burn execution exec-2357ad3074fe

- ts: 2026-10-08T20:54:39Z
- lane: nvidia
- task_id: task-7cec136e7a13
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for source_id in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5041b269fce2bcc6
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16832
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2357ad3074fe"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2357ad3074fe.txt

## Output excerpt

#[cfg(test)]
mod tests_source_id {
    use super::source_id;

    #[test]
    fn happy_path_unknown_git_hash() {
        let id = source_id();
        if id == "unknown-no-git-head" {
            assert_eq!(id, "unknown-no-git-head");
        } else {
            assert!(id.starts_with("git:"));
            let suffix = &id[4..];
            assert!(suffix.len() <= 12);
        }
    }

    #[test]
    fn boundary_short_hash() {
        let id = source_id();
        let hash = env!("GIT_HASH");
        if hash.len() < 12 {
            let expected = format!("git:{hash}");
            assert_eq!(id, expected);
        } else {
            assert!(id.starts_with("git:"));
        }
    }

    #[test]
    fn boundary_long_hash() {
        let id = source_id();
        let hash = env!("GIT_HASH");
        if hash.len() >= 12 {
            let expected = format!("git:{}", &hash[..12]);
            assert_eq!(id, expected);
        } else {
            assert_eq!(id, format!("git:{hash}"));
        }
    }

    #[test]
    fn error_path_no_panic() {
        let _ = source_id();
        let _ = source_id();
    }

    #[test]
    fn error_path_non_empty() {
        let id = source_id();
        assert!(!id.is_empty(), "source_id must not be empty");
    }

    #[test]
    fn adversarial_deterministic() {
        let first = source_id();
        let second = source_id();
        assert_eq!(first, second);
        assert!(!first.chars().any(|c| c.is_control()), "source_id must not contain control characters");
    }
}
