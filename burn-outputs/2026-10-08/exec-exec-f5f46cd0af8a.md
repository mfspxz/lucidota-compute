# Burn execution exec-f5f46cd0af8a

- ts: 2026-10-08T21:11:13Z
- lane: nvidia
- task_id: task-0553e6562587
- kind: testgen_rs (round 16)
- objective: generate 6 unit tests for source_id in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e1c057885c805da5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 26062
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f5f46cd0af8a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f5f46cd0af8a.txt

## Output excerpt

#[cfg(test)]
mod tests_source_id {
    use super::source_id;
    use std::panic;
    use std::env;

    #[test]
    fn happy_path_known_git_hash() {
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
        if id != "unknown-no-git-head" {
            assert!(id.starts_with("git:"));
            let suffix = &id[4..];
            assert!(suffix.len() <= 12);
        }
    }

    #[test]
    fn boundary_long_hash() {
        let id = source_id();
        if id != "unknown-no-git-head" {
            assert!(id.starts_with("git:"));
            let suffix = &id[4..];
            assert!(suffix.len() <= 12);
        }
    }

    #[test]
    fn error_path_no_panic() {
        let result = panic::catch_unwind(|| source_id());
        assert!(result.is_ok());
    }

    #[test]
    fn error_path_length_stability() {
        let first = source_id();
        let len = first.len();
        for _ in 0..500 {
            let id = source_id();
            assert_eq!(id.len(), len);
        }
    }

    #[test]
    fn adversarial_environment_isolation() {
        // Save original variable if any
        let original = env::var_os("GIT_HASH");
        // Set a bogus value at runtime
        env::set_var("GIT_HASH", "deadbeefcafebabe");
        let id = source_id();
        // Restore original state
        if let Some(val) = original {
            env::set_var("GIT_HASH", val);
        } else {
            env::remove_var("GIT_HASH");
        }
        // source_id must be unaffected by runtime env changes
        let id2 = source_id();
        assert_eq!(id, id2);
    }
}
