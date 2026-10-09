# Burn execution exec-b27078a3dc63

- ts: 2026-10-08T20:49:43Z
- lane: nvidia
- task_id: task-da421bc6ca40
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for now_iso in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8d9c86c95467d6ae
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23535
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b27078a3dc63"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b27078a3dc63.txt

## Output excerpt

#[cfg(test)]
mod tests_now_iso {
    use super::*;
    use std::time::{SystemTime, UNIX_EPOCH};
    use std::thread;

    #[test]
    fn now_iso_returns_valid_iso8601_within_tolerance() {
        let s = now_iso();
        let secs = parse_iso8601(&s).expect("now_iso output must parse");
        let now = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .expect("time went backwards")
            .as_secs();
        assert!(
            secs <= now + 2 && secs >= now.saturating_sub(2),
            "timestamp {} not close to now {}",
            secs,
            now
        );
    }

    #[test]
    fn now_iso_has_fixed_format() {
        let s = now_iso();
        assert_eq!(s.len(), 20);
        assert_eq!(s.as_bytes()[19], b'Z');
        assert!(s.ends_with('Z'));
    }

    #[test]
    fn now_iso_is_monotonic_non_decreasing() {
        let first = now_iso();
        thread::sleep(std::time::Duration::from_millis(10));
        let second = now_iso();
        let f = parse_iso8601(&first).expect("first parse");
        let s = parse_iso8601(&second).expect("second parse");
        assert!(s >= f, "time went backwards: {} < {}", s, f);
        assert!(s - f <= 3, "unexpected jump: {} -> {}", f, s);
    }

    #[test]
    fn now_iso_has_no_timezone_offset() {
        let s = now_iso();
        let after_t = &s[11..];
        assert!(!after_t.contains('+') && !after_t.contains('-'));
    }

    #[test]
    fn now_iso_has_no_fractional_seconds() {
        let s = now_iso();
        assert!(!s.contains('.'));
    }

    #[test]
    fn now_iso_resists_adversarial_repeated_calls() {
        for _ in 0..10_000 {
            let s = now_iso();
            let _ = parse_iso8601(&s).expect("adversarial call produced invalid ISO");
        }
    }
}
