# Burn execution exec-5810900cdd81

- ts: 2026-10-08T21:10:49Z
- lane: nvidia
- task_id: task-4b4fc5591d67
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for known_date in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6414c33c61bd4289
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 51196
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5810900cdd81"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5810900cdd81.txt

## Output excerpt

#[cfg(test)]
mod tests_known_date {
    use super::*;
    use std::env;

    #[test]
    fn test_known_date_returns_expected_value() {
        assert_eq!(known_date(), "2026-10-08T17:00:00Z");
    }

    #[test]
    fn test_known_date_is_not_empty() {
        let s = known_date();
        assert!(!s.is_empty());
    }

    #[test]
    fn test_known_date_matches_iso8601_pattern() {
        let s = known_date();
        assert_eq!(s.len(), 20);
        assert_eq!(s.chars().nth(4), Some('-'));
        assert_eq!(s.chars().nth(7), Some('-'));
        assert_eq!(s.chars().nth(10), Some('T'));
        assert_eq!(s.chars().nth(13), Some(':'));
        assert_eq!(s.chars().nth(16), Some(':'));
        assert_eq!(s.chars().nth(19), Some('Z'));
        for (i, c) in s.chars().enumerate() {
            if matches!(i, 4 | 7 | 10 | 13 | 16 | 19) { continue }
            assert!(c.is_ascii_digit(), "non-digit at position {}", i);
        }
    }

    #[test]
    fn test_known_date_does_not_contain_spaces() {
        let s = known_date();
        assert!(!s.contains(' '));
    }

    #[test]
    fn test_known_date_is_unaffected_by_timezone_env() {
        env::set_var("TZ", "UTC+12");
        let s1 = known_date();
        env::remove_var("TZ");
        let s2 = known_date();
        assert_eq!(s1, s2);
    }
}
