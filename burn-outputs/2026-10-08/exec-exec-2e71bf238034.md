# Burn execution exec-2e71bf238034

- ts: 2026-10-08T20:53:47Z
- lane: nvidia
- task_id: task-5a9a2b27d587
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for now_iso in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4fcf37ac160e02e8
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18241
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2e71bf238034"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2e71bf238034.txt

## Output excerpt

#[cfg(test)]
mod tests_now_iso {
    use super::*;
    use std::env;

    fn is_iso8601_utc(s: &str) -> bool {
        if s.len() != 20 {
            return false;
        }
        let b = s.as_bytes();
        if b[4] != b'-' || b[7] != b'-' || b[10] != b'T' || b[13] != b':' || b[16] != b':' || b[19] != b'Z' {
            return false;
        }
        for &idx in &[0usize, 1, 2, 3, 5, 6, 8, 9, 11, 12, 14, 15, 17, 18] {
            if !b[idx].is_ascii_digit() {
                return false;
            }
        }
        true
    }

    #[test]
    fn returns_expected_length() {
        let s = now_iso();
        assert_eq!(s.len(), 20, "now_iso should return a 20‑character ISO‑8601 UTC string");
    }

    #[test]
    fn has_correct_iso8601_structure() {
        let s = now_iso();
        assert!(is_iso8601_utc(&s), "now_iso output does not match YYYY-MM-DDTHH:MM:SSZ format");
    }

    #[test]
    fn ends_with_zulu_indicator() {
        let s = now_iso();
        assert_eq!(s.chars().last(), Some('Z'), "now_iso must end with 'Z' indicating UTC");
    }

    #[test]
    fn contains_no_lowercase_letters() {
        let s = now_iso();
        assert!(!s.chars().any(|c| c.is_ascii_lowercase()), "now_iso must not contain lowercase letters");
    }

    #[test]
    fn contains_no_whitespace() {
        let s = now_iso();
        assert!(!s.chars().any(|c| c.is_whitespace()), "now_iso must not contain whitespace characters");
    }

    #[test]
    fn immune_to_timezone_environment_variable() {
        let original = env::var("TZ").ok();
        env::set_var("TZ", "UTC+5");
        let first = now_iso();
        env::set_var("TZ", "America/New_York");
        let second = now_iso();
        if let Some(val) = original {
            env::set_var("TZ", val);
        } else {
            env::remove_var("TZ");
        }
        assert_eq!(first, second, "now_iso should be unaffected by the TZ environment variable");
    }
}
