# Burn execution exec-ed5043c65807

- ts: 2026-10-08T20:30:20Z
- lane: nvidia
- task_id: task-0a09274c59df
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for now_iso in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3b0c0d1f5b47bf25
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25510
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ed5043c65807"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ed5043c65807.txt

## Output excerpt

#[cfg(test)]
mod tests_now_iso {
    use super::{now_iso, iso8601, now_secs, parse_iso8601};
    use std::time::Instant;

    #[test]
    fn now_iso_matches_iso8601() {
        let expected = iso8601(now_secs());
        let actual = now_iso();
        assert_eq!(actual, expected);
    }

    #[test]
    fn now_iso_parses_ok() {
        let s = now_iso();
        assert!(parse_iso8601(&s).is_ok());
    }

    #[test]
    fn now_iso_format_and_length() {
        let s = now_iso();
        assert_eq!(s.len(), 20);
        let b = s.as_bytes();
        assert_eq!(b[4], b'-');
        assert_eq!(b[7], b'-');
        assert_eq!(b[10], b'T');
        assert_eq!(b[13], b':');
        assert_eq!(b[16], b':');
        assert_eq!(b[19], b'Z');
        for &byte in &[
            &b[0..4],
            &b[5..7],
            &b[8..10],
            &b[11..13],
            &b[14..16],
            &b[17..19],
        ]
        .concat()
        {
            assert!(byte.is_ascii_digit());
        }
    }

    #[test]
    fn now_iso_no_lowercase_z() {
        let s = now_iso();
        assert!(!s.contains('z'));
    }

    #[test]
    fn now_iso_no_timezone_offset() {
        let s = now_iso();
        let after_t = &s[11..];
        assert!(!after_t.contains('+') && !after_t.contains('-'));
    }

    #[test]
    fn now_iso_adversarial_time_not_stale() {
        let start = Instant::now();
        let secs_before = now_secs();
        let iso = now_iso();
        let secs_after = now_secs();
        let parsed = parse_iso8601(&iso).expect("now_iso should produce valid ISO");
        assert!(parsed >= secs_before);
        assert!(parsed <= secs_after + 1);
        let elapsed = start.elapsed();
        assert!(elapsed.as_millis() < 100);
    }
}
