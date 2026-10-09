# Burn execution exec-f0b66ee80692

- ts: 2026-10-08T21:07:00Z
- lane: nvidia
- task_id: task-3fd19105c273
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for now_secs in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e59d7d42cf2d19b1
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 26039
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f0b66ee80692"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f0b66ee80692.txt

## Output excerpt

#[cfg(test)]
mod tests_now_secs {
    use super::*;
    use std::time::{SystemTime, UNIX_EPOCH};

    #[test]
    fn now_secs_is_after_epoch() {
        let secs = now_secs();
        assert!(secs > 0, "now_secs should be later than UNIX_EPOCH");
    }

    #[test]
    fn now_secs_is_monotonic_non_decreasing() {
        let first = now_secs();
        // Sleep a tiny amount to increase chance of time advancing.
        std::thread::sleep(std::time::Duration::from_millis(5));
        let second = now_secs();
        assert!(second >= first, "now_secs should not go backwards");
    }

    #[test]
    fn now_secs_lies_within_expected_range() {
        let secs = now_secs();
        // Rough bounds: year 2000 … year 2100.
        assert!(secs >= 946_684_800);
        assert!(secs <= 4_102_444_800);
    }

    #[test]
    fn now_secs_does_not_panic_under_repeated_invocation() {
        for _ in 0..10_000 {
            let _ = now_secs();
        }
    }

    #[test]
    fn now_secs_underlying_duration_since_errors_before_epoch() {
        // Verify that the unwrap in now_secs would panic if SystemTime < UNIX_EPOCH.
        let before = UNIX_EPOCH.checked_sub(std::time::Duration::from_secs(1));
        if let Some(t) = before {
            let err = t.duration_since(UNIX_EPOCH).unwrap_err();
            assert!(err.is_err());
        }
    }

    #[test]
    fn now_secs_produces_valid_iso8601_string() {
        let secs = now_secs();
        let iso = iso8601(secs);
        // Basic sanity checks: correct length and pattern.
        assert_eq!(iso.len(), 20);
        assert_eq!(iso.as_bytes()[4], b'-');
        assert_eq!(iso.as_bytes()[7], b'-');
        assert_eq!(iso.as_bytes()[10], b'T');
        assert_eq!(iso.as_bytes()[13], b':');
        assert_eq!(iso.as_bytes()[16], b':');
        assert_eq!(iso.as_bytes()[19], b'Z');
        // Ensure all other characters are ASCII digits.
        for (i, &b) in iso.as_bytes().iter().enumerate() {
            if matches!(i, 4 | 7 | 10 | 13 | 16 | 19) {
                continue;
            }
            assert!(b.is_ascii_digit(), "non‑digit at position {}: {}", i, b as char);
        }
    }
}
