# Burn execution exec-80d1151a927c

- ts: 2026-10-08T20:50:27Z
- lane: nvidia
- task_id: task-98ca809f4afd
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 87a0b4729cfbe6ce
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13787
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-80d1151a927c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-80d1151a927c.txt

## Output excerpt

#[cfg(test)]
mod tests_iso8601 {
    use super::iso8601;

    #[test]
    fn happy_epoch() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn happy_leap_year() {
        // 2020-02-29T00:00:00Z
        assert_eq!(iso8601(1582934400), "2020-02-29T00:00:00Z");
    }

    #[test]
    fn happy_max_seconds() {
        let s = iso8601(u64::MAX);
        assert_eq!(s.len(), 20);
        assert!(s.chars().nth(4) == Some('-'));
        assert!(s.chars().nth(7) == Some('-'));
        assert!(s.chars().nth(10) == Some('T'));
        assert!(s.chars().nth(13) == Some(':'));
        assert!(s.chars().nth(16) == Some(':'));
        assert_eq!(s.as_bytes()[19], b'Z');
    }

    #[test]
    fn error_invalid_month() {
        let s = iso8601(0);
        let month = &s[5..7];
        assert_ne!(month, "13");
    }

    #[test]
    fn error_invalid_day() {
        let s = iso8601(0);
        let day = &s[8..10];
        assert_ne!(day, "00");
    }

    #[test]
    fn adversarial_hostile_input() {
        let s = iso8601(u64::MAX);
        assert_eq!(s.len(), 20);
        assert!(s.ends_with('Z'));
    }
}
