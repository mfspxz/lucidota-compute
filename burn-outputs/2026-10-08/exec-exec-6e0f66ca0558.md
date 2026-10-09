# Burn execution exec-6e0f66ca0558

- ts: 2026-10-08T20:45:03Z
- lane: nvidia
- task_id: task-b87bc17c3635
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for source_id in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3d6bc797e44f92b1
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23168
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6e0f66ca0558"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6e0f66ca0558.txt

## Output excerpt

#[cfg(test)]
mod tests_source_id {
    use super::source_id;

    #[test]
    fn returns_correct_value() {
        let h = env!("GIT_HASH");
        let expected = if h == "unknown-no-git-head" {
            h.to_string()
        } else {
            format!("git:{}", &h[..12.min(h.len())])
        };
        assert_eq!(source_id(), expected);
    }

    #[test]
    fn length_matches_expectation() {
        let h = env!("GIT_HASH");
        let s = source_id();
        if h == "unknown-no-git-head" {
            assert_eq!(s.len(), h.len());
        } else {
            let expected_len = 4 + 12.min(h.len());
            assert_eq!(s.len(), expected_len);
        }
    }

    #[test]
    fn has_git_prefix_when_not_unknown() {
        let h = env!("GIT_HASH");
        if h != "unknown-no-git-head" {
            assert!(source_id().starts_with("git:"));
        }
    }

    #[test]
    fn contains_no_newline_or_control_chars() {
        let s = source_id();
        assert!(!s.contains('\n'));
        assert!(!s.contains('\r'));
        for ch in s.chars() {
            assert!(!ch.is_control(), "found control char: {:?}", ch);
        }
    }

    #[test]
    fn does_not_panic_when_used_in_format() {
        let s = source_id();
        let _ = format!("source_id={}", s);
        let _ = format!("{:?}", s);
    }

    #[test]
    fn resists_json_injection() {
        let s = source_id();
        assert!(!s.contains('\"'));
        assert!(!s.contains('\\'));
        for ch in s.chars() {
            assert!(!ch.is_control());
        }
    }
}
