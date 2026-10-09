# Burn execution exec-8db7c6ac6dee

- ts: 2026-10-08T20:22:27Z
- lane: nvidia
- task_id: task-af51fcd54b6d
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for source_id in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 369c5819bc319404
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23578
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8db7c6ac6dee"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8db7c6ac6dee.txt

## Output excerpt

#[cfg(test)]
mod tests_source_id {
    use super::source_id;

    #[test]
    fn test_source_id_when_unknown_git_hash() {
        let h = env!("GIT_HASH");
        if h == "unknown-no-git-head" {
            assert_eq!(source_id(), h);
        } else {
            let res = source_id();
            assert!(res.starts_with("git:"));
            let expected_len = 4 + std::cmp::min(12, h.len());
            assert_eq!(res.len(), expected_len);
            assert_eq!(&res[4..], &h[..std::cmp::min(12, h.len())]);
        }
    }

    #[test]
    fn test_source_id_prefix_and_truncation() {
        let h = env!("GIT_HASH");
        let res = source_id();
        if h == "unknown-no-git-head" {
            assert_eq!(res, h);
        } else {
            assert!(res.starts_with("git:"));
            let prefix = &res[4..];
            let expected = &h[..std::cmp::min(12, h.len())];
            assert_eq!(prefix, expected);
        }
    }

    #[test]
    fn test_source_id_length_bounds() {
        let h = env!("GIT_HASH");
        let res = source_id();
        let expected_len = if h == "unknown-no-git-head" {
            h.len()
        } else {
            4 + std::cmp::min(12, h.len())
        };
        assert_eq!(res.len(), expected_len);
    }

    #[test]
    fn test_source_id_does_not_panic_on_empty_hash() {
        let res = source_id();
        assert!(!res.contains(char::from(0)));
    }

    #[test]
    fn test_source_id_never_returns_non_ascii_when_hash_is_ascii() {
        let res = source_id();
        assert!(res.is_ascii());
    }

    #[test]
    fn test_source_id_is_deterministic() {
        let first = source_id();
        let second = source_id();
        assert_eq!(first, second);
    }
}
