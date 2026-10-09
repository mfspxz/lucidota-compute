# Burn execution exec-b12e846bf14a

- ts: 2026-10-08T20:41:45Z
- lane: nvidia
- task_id: task-aa83e97a2e00
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for source_id in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 449a209f73d3a561
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19955
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b12e846bf14a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b12e846bf14a.txt

## Output excerpt

#[cfg(test)]
mod tests_source_id {
    use super::source_id;
    use std::option_env;

    #[test]
    fn test_unknown_git_hash_branch() {
        if option_env!("GIT_HASH") == Some("unknown-no-git-head") {
            assert_eq!(source_id(), "unknown-no-git-head");
        }
    }

    #[test]
    fn test_known_git_hash_prefix() {
        if let Some(hash) = option_env!("GIT_HASH") {
            if hash != "unknown-no-git-head" {
                let expected = format!("git:{}", &hash[..12.min(hash.len())]);
                assert_eq!(source_id(), expected);
            }
        }
    }

    #[test]
    fn test_hash_suffix_length_boundary() {
        if let Some(hash) = option_env!("GIT_HASH") {
            if hash != "unknown-no-git-head" {
                let s = source_id();
                assert!(s.starts_with("git:"));
                let suffix = &s[4..];
                assert!(suffix.len() <= 12);
                assert_eq!(suffix, &hash[..12.min(hash.len())]);
            }
        }
    }

    #[test]
    fn test_source_id_non_empty() {
        let s = source_id();
        assert!(!s.is_empty());
    }

    #[test]
    fn test_source_id_utf8_validity() {
        let s = source_id();
        assert!(std::str::from_utf8(s.as_bytes()).is_ok());
    }

    #[test]
    fn test_source_id_resists_long_hash() {
        if let Some(hash) = option_env!("GIT_HASH") {
            if hash != "unknown-no-git-head" {
                let s = source_id();
                let expected_suffix = &hash[..12.min(hash.len())];
                assert_eq!(&s[4..], expected_suffix);
                assert_eq!(s.len(), 4 + expected_suffix.len());
            }
        }
    }
}
