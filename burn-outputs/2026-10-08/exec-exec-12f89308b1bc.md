# Burn execution exec-12f89308b1bc

- ts: 2026-10-08T20:34:27Z
- lane: nvidia
- task_id: task-d7ffcf1c0f74
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for now_iso in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9fdc8af096681ed0
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21937
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-12f89308b1bc"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-12f89308b1bc.txt

## Output excerpt

#[cfg(test)]
mod tests_now_iso {
    use super::*;
    use std::thread;
    use std::time::Duration;

    #[test]
    fn happy_path_non_empty() {
        let s = now_iso();
        assert!(!s.is_empty(), "now_iso should return a non‑empty string");
    }

    #[test]
    fn happy_path_iso8601_format() {
        let s = now_iso();
        assert_eq!(s.len(), 20, "ISO8601 timestamp with Z suffix must be 20 chars");
        assert_eq!(s.chars().nth(4), Some('-'));
        assert_eq!(s.chars().nth(7), Some('-'));
        assert_eq!(s.chars().nth(10), Some('T'));
        assert_eq!(s.chars().nth(13), Some(':'));
        assert_eq!(s.chars().nth(16), Some(':'));
        assert_eq!(s.chars().last(), Some('Z'));
    }

    #[test]
    fn happy_path_year_bounds() {
        let s = now_iso();
        let year_part = &s[0..4];
        let year: i32 = year_part.parse().expect("year must be numeric");
        assert!(year >= 1970, "year should not be before the Unix epoch");
        assert!(year <= 9999, "year should not exceed ISO 8601 practical limit");
    }

    #[test]
    fn error_path_year_not_before_epoch() {
        let s = now_iso();
        let year: i32 = s[0..4].parse().expect("year numeric");
        assert!(year >= 1970, "now_iso must not produce a pre‑epoch year");
    }

    #[test]
    fn error_path_year_not_exceeding_limit() {
        let s = now_iso();
        let year: i32 = s[0..4].parse().expect("year numeric");
        assert!(year <= 9999, "now_iso must not produce an unreasonably large year");
    }

    #[test]
    fn adversarial_stress_no_panic() {
        for _ in 0..10_000 {
            let s = now_iso();
            assert_eq!(s.len(), 20);
            assert_eq!(s.chars().last(), Some('Z'));
        }
    }
}
