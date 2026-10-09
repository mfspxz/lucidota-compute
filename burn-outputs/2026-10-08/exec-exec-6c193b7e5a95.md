# Burn execution exec-6c193b7e5a95

- ts: 2026-10-08T20:25:39Z
- lane: nvidia
- task_id: task-23181feb59c3
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for source_id in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 59e61b55f2bad121
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22877
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6c193b7e5a95"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6c193b7e5a95.txt

## Output excerpt

#[cfg(test)]
mod tests_source_id {
    use super::source_id;

    #[test]
    fn test_source_id_returns_string() {
        let id = source_id();
        assert!(!id.is_empty());
    }

    #[test]
    fn test_source_id_git_prefix_when_hash_long_enough() {
        let id = source_id();
        if let Some(stripped) = id.strip_prefix("git:") {
            assert_eq!(stripped.len(), 12.min(env!("GIT_HASH").len()));
            assert_eq!(stripped, &env!("GIT_HASH")[..12.min(env!("GIT_HASH").len())]);
        } else {
            assert_eq!(id, env!("GIT_HASH"));
        }
    }

    #[test]
    fn test_source_id_git_prefix_when_hash_short() {
        let id = source_id();
        if env!("GIT_HASH").len() < 12 {
            assert_eq!(id, format!("git:{}", env!("GIT_HASH")));
        } else {
            assert!(id.starts_with("git:"));
        }
    }

    #[test]
    fn test_source_id_does_not_panic_on_empty_hash() {
        if env!("GIT_HASH").is_empty() {
            assert_eq!(source_id(), "");
        } else {
            let _ = source_id();
        }
    }

    #[test]
    fn test_source_id_unknown_git_head_case() {
        if env!("GIT_HASH") == "unknown-no-git-head" {
            assert_eq!(source_id(), "unknown-no-git-head");
        } else {
            assert_ne!(source_id(), "unknown-no-git-head");
        }
    }

    #[test]
    fn test_source_id_adversarial_caller() {
        for _ in 0..10_000 {
            let id = source_id();
            assert!(!id.contains('\0'));
            assert_eq!(id.len(), id.chars().count());
        }
    }
}
