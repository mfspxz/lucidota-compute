# Burn execution exec-9c68a1107fd7

- ts: 2026-10-09T04:43:39Z
- lane: nvidia
- task_id: task-54024060b500
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for source_id in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8a769fb5a430a2c4
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22003
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9c68a1107fd7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9c68a1107fd7.txt

## Output excerpt

#[cfg(test)]
mod tests_source_id {
    use super::source_id;
    use std::panic;
    use std::thread;

    #[test]
    fn test_source_id_returns_non_empty_string() {
        let s = source_id();
        assert!(!s.is_empty(), "source_id should not be empty");
    }

    #[test]
    fn test_source_id_when_unknown_git_head() {
        let h = env!("GIT_HASH");
        if h == "unknown-no-git-head" {
            assert_eq!(source_id(), h);
        }
    }

    #[test]
    fn test_source_id_git_prefix_and_truncation() {
        let h = env!("GIT_HASH");
        if h != "unknown-no-git-head" {
            let s = source_id();
            assert!(s.starts_with("git:"));
            let hash_part = &s[4..];
            let expected_len = usize::min(12, h.len());
            assert_eq!(hash_part.len(), expected_len);
            assert_eq!(hash_part, &h[..expected_len]);
        }
    }

    #[test]
    fn test_source_id_does_not_panic_under_stress() {
        for _ in 0..10_000 {
            let result = panic::catch_unwind(|| source_id());
            assert!(result.is_ok(), "source_id should not panic");
        }
    }

    #[test]
    fn test_source_id_is_deterministic() {
        let a = source_id();
        let b = source_id();
        assert_eq!(a, b, "source_id should return same value on successive calls");
    }

    #[test]
    fn test_source_id_is_thread_safe_adversarial() {
        let mut handles = Vec::new();
        for _ in 0..20 {
            handles.push(thread::spawn(|| source_id()));
        }
        let mut results =
