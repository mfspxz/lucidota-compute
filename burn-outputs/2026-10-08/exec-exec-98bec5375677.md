# Burn execution exec-98bec5375677

- ts: 2026-10-08T20:32:11Z
- lane: nvidia
- task_id: task-923a50ff2f92
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for source_id in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d4d65a8bd293936c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 26989
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-98bec5375677"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-98bec5375677.txt

## Output excerpt

#[cfg(test)]
mod tests_source_id {
    use super::source_id;
    use std::env;

    fn with_git_hash<F>(value: &str, f: F)
    where
        F: FnOnce(),
    {
        env::set_var("GIT_HASH", value);
        f();
        env::remove_var("GIT_HASH");
    }

    #[test]
    fn test_unknown_git_hash_returns_plain() {
        with_git_hash("unknown-no-git-head", || {
            assert_eq!(source_id(), "unknown-no-git-head");
        });
    }

    #[test]
    fn test_exact_twelve_char_hash() {
        with_git_hash("abcdef123456", || {
            assert_eq!(source_id(), "git:abcdef123456");
        });
    }

    #[test]
    fn test_longer_than_twelve_char_hash() {
        with_git_hash("abcdef1234567890abcd", || {
            assert_eq!(source_id
