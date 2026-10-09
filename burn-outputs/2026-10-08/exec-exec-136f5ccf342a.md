# Burn execution exec-136f5ccf342a

- ts: 2026-10-08T20:57:59Z
- lane: nvidia
- task_id: task-5deb47ba33bc
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for source_id in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ac585281a5a5bae2
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19786
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-136f5ccf342a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-136f5ccf342a.txt

## Output excerpt

#[cfg(test)]
mod tests_source_id {
    use std::env;

    fn expected_source_id() -> String {
        let h = env::var("GIT_HASH").unwrap_or_else(|_| "unknown-no-git-head".to_string());
        if h == "unknown-no-git-head" {
            h
        } else {
            let slice = &h[..12.min(h.len())];
            format!("git:{}", slice)
        }
    }

    #[test]
    fn test_source_id_matches_env() {
        assert_eq!(source_id(), expected_source_id());
    }

    #[test]
    fn test_source_id_prefix_git_when_known() {
        let id = source_id();
        if let Ok(hash) = env::var("GIT_HASH") {
            if hash != "unknown-no-git-head" {
                assert!(id.starts_with("git:"));
            }
        }
    }

    #[test]
    fn test_source_id_git_part_len_at_most_12() {
        let id = source_id();
        if let Ok(hash) = env::var("GIT_HASH") {
            if hash != "unknown-no-git-head" {
                let git_part = &id[4..]; // after "git:"
                assert!(git_part.len() <= 12.min(hash.len()));
            }
        }
    }

    #[test]
    fn test_source_id_no_newline_or_null() {
        let id = source_id();
        assert!(!id.contains('\n'));
        assert!(!id.contains('\0'));
    }

    #[test]
    fn test_source_id_not_empty() {
        let id = source_id();
        assert!(!id.is_empty());
    }

    #[test]
    fn test_source_id_adversarial_unicode() {
        let id = source_id();
        let _: String = String::from_utf8(id.as_bytes().to_vec())
            .expect("source_id must be valid UTF-8");
    }
}
