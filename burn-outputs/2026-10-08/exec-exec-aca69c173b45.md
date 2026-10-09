# Burn execution exec-aca69c173b45

- ts: 2026-10-08T21:06:07Z
- lane: nvidia
- task_id: task-25babbcf39c8
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for now_iso in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8225e7107298890a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27504
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-aca69c173b45"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-aca69c173b45.txt

## Output excerpt

#[cfg(test)]
mod tests_now_iso {
    use super::*;
    use std::time::{SystemTime, UNIX_EPOCH};

    #[test]
    fn now_iso_is_valid_iso8601() {
        let s = now_iso();
        assert_eq!(s.len(), 20);
        assert_eq!(s.as_bytes()[4], b'-');
        assert_eq!(s.as_bytes()[7], b'-');
        assert_eq!(s.as_bytes()[10], b'T');
        assert_eq!(s.as_bytes()[13], b':');
        assert_eq!(s.as_bytes()[16], b':');
        assert_eq!(s.as_bytes()[19], b'Z');
        let _ = parse_iso8601(&s).expect("now_iso output should parse");
    }

    #[test]
    fn now_iso_monotonic_within_tolerance() {
        let start = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .expect("time before epoch")
            .as_secs();
        let s = now_iso();
        let parsed = parse_iso8601(&s).expect("now_iso output should parse");
        let now = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .expect("time before epoch")
            .as_secs();
        assert!((parsed as i64 - now as i64).abs() <= 2);
    }

    #[test]
    fn now_iso_matches_iso8601_of_now_secs() {
        let secs = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .expect("time before epoch")
            .as_secs();
        let expected = iso8601(secs);
        assert_eq!(now_iso(), expected);
    }

    #[test]
    fn now_iso_resists_leap_second() {
        let s = now_iso();
        assert_ne!(&s[17..19], "60");
    }

    #[test]
    fn now_iso_rejects_tampered_output() {
        let mut bad = now_iso();
        bad.push('X');
        assert!(parse_iso8601(&bad).is_err());
        let mut bad2 = now_iso();
        bad2.replace_range(10..11, "x");
        assert!(parse_iso8601(&bad2).is_err());
    }

    #[test]
    fn now_iso_adversarial_input_to_parse() {
        let cases = [
            "",
            "0000-00-00T00:00:00Z",
            "9999-99-99T99:99:99Z",
            "2026-10-08T17:00:00z",
            "2026-10-08T17:00:00",
            "2026-10-08T17:00:00ZZ",
            "2026-10-08T17:00:00Z\x00",
            "2026-10-08T17:00:00Z\u{10FFFF}",
        ];
        for &s in &cases {
            assert!(parse_iso8601(s).is_err(), "parse_iso8601 should err on {:?}", s);
        }
    }
}
