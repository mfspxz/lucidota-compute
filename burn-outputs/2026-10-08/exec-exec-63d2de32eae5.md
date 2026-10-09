# Burn execution exec-63d2de32eae5

- ts: 2026-10-08T20:16:17Z
- lane: nvidia
- task_id: task-1997cbdb745e
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for now_iso in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 96c4fb10bca590e2
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 29035
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-63d2de32eae5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-63d2de32eae5.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_now_iso {
    use super::*;
    use std::time::{SystemTime, UNIX_EPOCH};

    #[test]
    fn happy_parses_and_recent() {
        let s = now_iso();
        let secs = parse_iso8601(&s).expect("now_iso must produce valid ISO8601");
        let now = now_secs();
        let diff = if secs >= now { secs - now } else { now - secs };
        assert!(diff <= 2, "timestamp too far from now: {} vs {}", secs, now);
    }

    #[test]
    fn happy_format_correct() {
        let s = now_iso();
        assert_eq!(s.len(), 20);
        assert_eq!(s.as_bytes()[4], b'-');
        assert_eq!(s.as_bytes()[7], b'-');
        assert_eq!(s.as_bytes()[10], b'T');
        assert_eq!(s.as_bytes()[13], b':');
        assert_eq!(s.as_bytes()[16], b':');
        assert_eq!(s.as_bytes()[19], b'Z');
    }

    #[test]
    fn happy_no_extra_chars() {
        let s = now_iso();
        assert!(!s.contains(' '));
        assert!(!s.contains('\0'));
    }

    #[test]
    fn error_parse_never_fails() {
        let s = now_iso();
        assert!(parse_iso8601(&s).is_ok());
    }

    #[test]
    fn error_shape_always_valid() {
        let s = now_iso();
        let b = s.as_bytes();
        assert!(b.len() == 20
            && b[4] == b'-' && b[7] == b'-' && b[10] == b'T'
            && b[13] == b':' && b[16] == b':' && b[19] == b'Z');
    }

    #[test]
    fn adversarial_extreme_values() {
        // Exercise the formatting path with the largest i64 value to ensure
        // no panics or malformed output leak into now_iso's output indirectly.
        let max_i64 = i64::MAX;
        let s = iso8601(max_i64);
        // The produced string must still be a valid ISO8601 timestamp.
        let _ = parse_iso8601(&s).expect("extreme value should format to parseable ISO8601");
        let b = s.as_bytes();
        assert_eq!(b.len(), 20);
        assert_eq!(b[19], b'Z');
    }
}
```
