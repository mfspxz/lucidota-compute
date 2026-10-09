# Burn execution exec-49a8b4ddab81

- ts: 2026-10-08T20:31:03Z
- lane: nvidia
- task_id: task-af605f81b5d2
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for now_iso in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 88352d31e421b58a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11542
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-49a8b4ddab81"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-49a8b4ddab81.txt

## Output excerpt

#[cfg(test)]
mod tests_now_iso {
    use super::*;

    #[test]
    fn happy_path_matches_iso8601() {
        let secs = now_secs();
        let expected = iso8601(secs);
        let actual = now_iso();
        assert_eq!(actual, expected);
    }

    #[test]
    fn happy_path_format() {
        let s = now_iso();
        assert_eq!(s.len(), 20);
        assert_eq!(s.chars().nth(4), Some('-'));
        assert_eq!(s.chars().nth(7), Some('-'));
        assert_eq!(s.chars().nth(10), Some('T'));
        assert_eq!(s.chars().nth(13), Some(':'));
        assert_eq!(s.chars().nth(16), Some(':'));
        assert_eq!(s.chars().nth(19), Some('Z'));
    }

    #[test]
    fn happy_path_monotonic() {
        let first = now_iso();
        std::thread::sleep(std::time::Duration::from_millis(1));
        let second = now_iso();
        assert!(first <= second);
    }

    #[test]
    fn error_path_not_empty() {
        let s = now_iso();
        assert!(!s.is_empty());
    }

    #[test]
    fn error_path_no_whitespace() {
        let s = now_iso();
        assert!(!s.contains(|c: char| c.is_whitespace()));
    }

    #[test]
    fn adversarial_many_calls() {
        for _ in 0..1000 {
            let s = now_iso();
            assert_eq!(s.len(), 20);
            assert_eq!(s.chars().last(), Some('Z'));
        }
    }
}
