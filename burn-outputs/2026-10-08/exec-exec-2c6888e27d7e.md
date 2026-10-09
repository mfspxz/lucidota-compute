# Burn execution exec-2c6888e27d7e

- ts: 2026-10-08T20:44:17Z
- lane: nvidia
- task_id: task-e1075b827846
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for now_iso in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 14e998ad408367aa
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 30138
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2c6888e27d7e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2c6888e27d7e.txt

## Output excerpt

#[cfg(test)]
mod tests_now_iso {
    use super::*;
    use std::time::{SystemTime, UNIX_EPOCH};

    #[test]
    fn test_format_length() {
        let s = now_iso();
        assert_eq!(s.len(), 20, "Expected ISO8601 length 20, got {}: {}", s.len(), s);
    }

    #[test]
    fn test_format_structure() {
        let s = now_iso();
        assert!(s.contains('-'), "Missing '-' in {}", s);
        assert!(s.contains('T'), "Missing 'T' in {}", s);
        assert!(s.contains(':'), "Missing ':' in {}", s);
        assert_eq!(s.chars().last(), Some('Z'), "Expected trailing Z, got {:?}", s.chars().last());
    }

    #[test]
    fn test_recent_time_plausible_year() {
        let s = now_iso();
        let year_str = &s[0..4];
        let year: i32 = year_str.parse().expect("Year not numeric");
        assert!(year >= 1970 && year <= 2100, "Year out of reasonable range: {}", year);
    }

    #[test]
    fn test_not_empty() {
        let s = now_iso();
        assert!(!s.is_empty(), "now_iso returned empty string");
    }

    #[test]
    fn test_no_whitespace() {
        let s = now_iso();
        assert!(!s.chars().any(char::is_whitespace), "now_iso contains whitespace: {:?}", s);
    }

    #[test]
    fn test_adversarial_loop() {
        for _ in 0..10_000 {
            let s = now_iso();
            assert_eq!(s.len(), 20);
            assert_eq!(s.chars().last(), Some('Z'));
            let year: i32 = s[0..4].parse().expect("Year not numeric");
            assert!(year >= 1900 && year <= 2200, "Year out of adversarial range: {}", year);
        }
    }
}
