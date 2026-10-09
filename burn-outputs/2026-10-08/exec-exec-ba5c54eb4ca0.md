# Burn execution exec-ba5c54eb4ca0

- ts: 2026-10-08T20:56:08Z
- lane: nvidia
- task_id: task-16eddf17bd32
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for now_iso in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0c2ccda159e7deeb
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18960
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ba5c54eb4ca0"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ba5c54eb4ca0.txt

## Output excerpt

#[cfg(test)]
mod tests_now_iso {
    use super::*;
    use std::{thread, time::Duration};

    #[test]
    fn now_iso_returns_correct_format() {
        let s = now_iso();
        assert_eq!(s.len(), 20);
        let b = s.as_bytes();
        assert_eq!(b[4], b'-');
        assert_eq!(b[7], b'-');
        assert_eq!(b[10], b'T');
        assert_eq!(b[13], b':');
        assert_eq!(b[16], b':');
        assert_eq!(b[19], b'Z');
        for (i, &byte) in b.iter().enumerate() {
            if i == 4 || i == 7 || i == 10 || i == 13 || i == 16 || i == 19 {
                continue;
            }
            assert!(byte.is_ascii_digit(), "non‑digit at position {}: {}", i, byte as char);
        }
    }

    #[test]
    fn now_iso_parses_to_recent_time() {
        let s = now_iso();
        let parsed = parse_iso8601(&s).expect("now_iso output should be parseable");
        let now = now_secs();
        let diff = if parsed > now { parsed - now } else { now - parsed };
        assert!(diff <= 2, "parsed timestamp {} differs from now_secs {} by >2s", parsed, now);
    }

    #[test]
    fn now_iso_monotonic_within_test() {
        let first = now_iso();
        thread::sleep(Duration::from_millis(10));
        let second = now_iso();
        let f = parse_iso8601(&first).expect("first parseable");
        let s = parse_iso8601(&second).expect("second parseable");
        assert!(s >= f, "now_iso went backwards: {} < {}", s, f);
    }

    #[test]
    fn now_iso_does_not_contain_offset() {
        let s = now_iso();
        assert!(!s.contains('+'), "now_iso should not contain offset sign");
        // exactly two hyphens in the date part
        assert_eq!(s.matches('-').count(), 2, "unexpected hyphens");
    }

    #[test]
    fn now_iso_no_fractional_seconds() {
        let s = now_iso();
        assert!(!s.contains('.'), "now_iso should not contain fractional seconds");
    }

    #[test]
    fn now_iso_resists_exhaustion() {
        for _ in 0..1000 {
            let s = now_iso();
            assert_eq!(s.len(), 20);
            let _ = parse_iso8601(&s).expect("should parse");
        }
    }
}
