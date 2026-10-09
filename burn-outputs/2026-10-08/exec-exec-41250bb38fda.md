# Burn execution exec-41250bb38fda

- ts: 2026-10-08T21:20:01Z
- lane: nvidia
- task_id: task-94abcee44185
- kind: testgen_rs (round 18)
- objective: generate 6 unit tests for iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 92f687fbc2861769
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16813
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-41250bb38fda"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-41250bb38fda.txt

## Output excerpt

#[cfg(test)]
mod tests_iso8601 {
    use super::*;

    #[test]
    fn epoch_zero() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn known_date() {
        assert_eq!(iso8601(1791478800), "2026-10-08T17:00:00Z");
    }

    #[test]
    fn max_u64_boundary() {
        let s = iso8601(u64::MAX);
        // Ensure we get a well‑formed ISO‑8601 string (no panic)
        assert_eq!(s.len(), 20);
        assert_eq!(&s[4..5], "-");
        assert_eq!(&s[7..8], "-");
        assert_eq!(&s[10..11], "T");
        assert_eq!(&s[13..14], ":");
        assert_eq!(&s[16..17], ":");
        assert_eq!(&s[19..20], "Z");
    }

    #[test]
    fn adversarial_large_input() {
        // Input chosen to trigger signed overflow in internal i64 calculations
        let s = iso8601(0xFFFF_FFFF_FFFF_FFFF);
        // Function must not panic; output must still end with Z and have correct separators
        assert_eq!(s.len(), 20);
        assert_eq!(&s[19..20], "Z");
        assert_eq!(&s[4..5], "-");
        assert_eq!(&s[7..8], "-");
        assert_eq!(&s[10..11], "T");
        assert_eq!(&s[13..14], ":");
        assert_eq!(&s[16..17], ":");
    }

    #[test]
    fn error_path_month_range() {
        for secs in 0u64..=86400 * 366 { // one leap year worth of seconds
            let s = iso8601(secs);
            let month: u8 = s[5..7].parse().expect("month parse");
            assert!(month >= 1 && month <= 12, "month out of range: {} from {}", month, s);
        }
    }

    #[test]
    fn error_path_hms_range() {
        for secs in 0u64..=86400 * 10 { // ten days
            let s = iso8601(secs);
            let hour: u8 = s[11..13].parse().expect("hour parse");
            let minute: u8 = s[14..16].parse().expect("minute parse");
            let second: u8 = s[17..19].parse().expect("second parse");
            assert!(hour < 24, "hour out of range: {} from {}", hour, s);
            assert!(minute < 60, "minute out of range: {} from {}", minute, s);
            assert!(second < 60, "second out of range: {} from {}", second, s);
        }
    }
}
