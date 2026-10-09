# Burn execution exec-fb4da390d263

- ts: 2026-10-08T20:19:08Z
- lane: nvidia
- task_id: task-d48091d05a01
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for source_id in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c9c59efda5bbf6fc
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17970
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fb4da390d263"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fb4da390d263.txt

## Output excerpt

#[cfg(test)]
mod tests_source_id {
    use super::source_id;
    use std::env;

    fn set_git_hash(val: &str) {
        env::set_var("GIT_HASH", val);
    }

    #[test]
    fn test_unknown_git_hash() {
        set_git_hash("unknown-no-git-head");
        assert_eq!(source_id(), "unknown-no-git-head");
    }

    #[test]
    fn test_short_hash() {
        set_git_hash("abc123");
        assert_eq!(source_id(), "git:abc123");
    }

    #[test]
    fn test_long_hash_truncated() {
        let long = "0123456789abcdef0123456789abcdef0123456789"; // 40 chars
        set_git_hash(long);
        let expected = format!("git:{}", &long[..12]);
        assert_eq!(source_id(), expected);
    }

    #[test]
    fn test_empty_hash() {
        set_git_hash("");
        assert_eq!(source_id(), "git:");
    }

    #[test]
    fn test_unicode_hash() {
        set_git_hash("🚀🌟🚀🌟🚀🌟🚀🌟🚀🌟");
        let out = source_id();
        assert!(out.starts_with("git:"));
    }

    #[test]
    fn test_adversarial_hash_with_control_chars() {
        set_git_hash("git\x00hash\x0A\xFF");
        let out = source_id();
        assert!(out.starts_with("git:"));
    }
}
