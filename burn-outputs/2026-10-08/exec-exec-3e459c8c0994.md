# Burn execution exec-3e459c8c0994

- ts: 2026-10-08T20:39:54Z
- lane: nvidia
- task_id: task-59aef00b229c
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for now_iso in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6eee3f013a616b6a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17692
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3e459c8c0994"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3e459c8c0994.txt

## Output excerpt

#[cfg(test)]
mod tests_now_iso {
    use super::*;
    use std::time::{SystemTime, UNIX_EPOCH};

    #[test]
    fn now_iso_monotonic() {
        let t1 = now_iso();
        assert_eq!(t1.len(), 20);
        let secs = parse_iso8601(&t1).expect("now_iso output should parse");
        let now = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .expect("time went backwards")
            .as_secs();
        // allow a few seconds drift due to test execution
        assert!((now as i64 - secs as i64).abs() < 5);
    }

    #[test]
    fn now_iso_boundary_epoch() {
        let s = now_iso();
        let b = s.as_bytes();
        assert_eq!(b.len(), 20);
        assert_eq!(b[19], b'Z');
    }

    #[test]
    fn now_iso_format_consistency() {
        let s = now_iso();
        let b = s.as_bytes();
        assert!(b[0].is_ascii_digit() && b[1].is_ascii_digit() && b[2].is_ascii_digit() && b[3].is_ascii_digit());
        assert_eq!(b[4], b'-');
        assert!(b[5].is_ascii_digit() && b[6].is_ascii_digit());
        assert_eq!(b[7], b'-');
        assert!(b[8].is_ascii_digit() && b[9].is_ascii_digit());
        assert_eq!(b[10], b'T');
        assert!(b[11].is_ascii_digit() && b[12].is_ascii_digit());
        assert_eq!(b[13], b':');
        assert!(b[14].is_ascii_digit() && b[15].is_ascii_digit());
        assert_eq!(b[16], b':');
        assert!(b[17].is_ascii_digit() && b[18].is_ascii_digit());
        assert_eq!(b[19], b'Z');
    }

    #[test]
    fn now_iso_tampered_fails_parse() {
        let mut s = now_iso();
        unsafe { s.as_bytes_mut()[19] = b'X'; }
        assert!(parse_iso8601(&s).is_err());
    }

    #[test]
    fn now_iso_length_zero_is_err() {
        assert!(parse_iso8601("").is_err());
    }

    #[test]
    fn now_iso_stress_adversarial() {
        let mut prev = 0u64;
        for _ in 0..100 {
            let s = now_iso();
            let cur = parse_iso8601(&s).expect("now_iso must parse");
            if cur < prev {
                // allow going backwards only if within 1 second (clock adjustments)
                assert!(prev - cur <= 1, "time went backwards more than 1 sec");
            }
            prev = cur;
        }
    }
}
