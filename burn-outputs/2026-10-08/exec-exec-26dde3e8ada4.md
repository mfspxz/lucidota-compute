# Burn execution exec-26dde3e8ada4

- ts: 2026-10-08T20:51:25Z
- lane: nvidia
- task_id: task-2014606bdafe
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for source_id in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e7e8c417101f452c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17030
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-26dde3e8ada4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-26dde3e8ada4.txt

## Output excerpt

#[cfg(test)]
mod tests_source_id {
    use super::source_id;
    use std::panic;

    #[test]
    fn test_source_id_returns_non_empty_string() {
        let s = source_id();
        assert!(!s.is_empty(), "source_id should not be empty");
    }

    #[test]
    fn test_source_id_format_is_expected() {
        let s = source_id();
        if s.starts_with("git:") {
            let hash = &s[4..];
            assert!(hash.len() <= 12, "hash part should be at most 12 hex digits");
            assert!(hash.chars().all(|c| c.is_ascii_hexdigit()), "hash part should be hex digits");
        } else {
            assert_eq!(s, "unknown-no-git-head", "if not git prefix must be unknown value");
        }
    }

    #[test]
    fn test_source_id_handles_short_hash() {
        let s = source_id();
        if s.starts_with("git:") {
            let hash = &s[4..];
            assert!(hash.len() <= 12);
        }
    }

    #[test]
    fn test_source_id_does_not_panic() {
        let result = panic::catch_unwind(|| source_id());
        assert!(result.is_ok(), "source_id should never panic");
    }

    #[test]
    fn test_source_id_is_deterministic() {
        let first = source_id();
        let second = source_id();
        assert_eq!(first, second, "source_id should return the same value on repeated calls");
    }

    #[test]
    fn test_source_id_resistant_to_env_tampering() {
        let original = source_id();
        std::env::set_var("GIT_HASH", "tampered-value");
        let after = source_id();
        assert_eq!(original, after, "source_id must be immutable to runtime environment changes");
    }
}
