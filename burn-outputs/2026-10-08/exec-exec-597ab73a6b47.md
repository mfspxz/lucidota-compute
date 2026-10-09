# Burn execution exec-597ab73a6b47

- ts: 2026-10-08T20:59:25Z
- lane: nvidia
- task_id: task-ed23b5da383e
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for now_iso in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e2657d309b59eab8
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18987
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-597ab73a6b47"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-597ab73a6b47.txt

## Output excerpt

#[cfg(test)]
mod tests_now_iso {
    use super::*;
    use std::time::{SystemTime, UNIX_EPOCH};

    #[test]
    fn test_now_iso_format() {
        let s = now_iso();
        assert_eq!(s.len(), 20);
        assert_eq!(s.as_bytes()[19], b'Z');
        assert_eq!(s.as_bytes()[4], b'-');
        assert_eq!(s.as_bytes()[7], b'-');
        assert_eq!(s.as_bytes()[10], b'T');
        assert_eq!(s.as_bytes()[13], b':');
        assert_eq!(s.as_bytes()[16], b':');
        // all other bytes should be ASCII digits
        for (i, &b) in s.as_bytes().iter().enumerate() {
            if i == 4 || i == 7 || i == 10 || i == 13 || i == 16 || i == 19 {
                continue;
            }
            assert!(b.is_ascii_digit(), "non-digit at position {}: {}", i, b);
        }
    }

    #[test]
    fn test_now_iso_parses_and_matches_now() {
        let iso = now_iso();
        let parsed = parse_iso8601(&iso).expect("now_iso output should be parseable");
        let now = now_secs();
        // allow up to 2 seconds drift due to test execution time
        let diff = if parsed > now { parsed - now } else { now - parsed };
        assert!(diff <= 2, "parsed timestamp {} differs from now_secs {} by >2s", parsed, now);
    }

    #[test]
    fn test_now_iso_monotonic() {
        let first = now_iso();
        let second = now_iso();
        let first_secs = parse_iso8601(&first).expect("first parseable");
        let second_secs = parse_iso8601(&second).expect("second parseable");
        assert!(second_secs >= first_secs,
                "now_iso should not go backwards: {} >= {}", first_secs, second_secs);
    }

    #[test]
    fn test_now_iso_not_empty() {
        let s = now_iso();
        assert!(!s.is_empty(), "now_iso should return a non-empty string");
    }

    #[test]
    fn test_now_iso_resists_panic() {
        // call many times; any panic would cause the test to fail
        for _ in 0..1000 {
            let result = std::panic::catch_unwind(|| now_iso());
            assert!(result.is_ok(), "now_iso should not panic");
        }
    }

    #[test]
    fn test_now_iso_adversarial_safety() {
        let s = now_iso();
        // ensure no control characters (0x00-0x1F, 0x7F) appear
        for &b in s.as_bytes() {
            assert!(b >= 0x20 && b != 0x7F,
                    "now_iso output contains invalid byte {} at position {}", b,
                    s.as_bytes().iter().position(|&x| x == b).unwrap());
        }
        // ensure it's valid UTF-8 (should be ASCII)
        assert!(std::str::from_utf8(&s).is_ok(), "now_iso output must be valid UTF-8");
    }
}
