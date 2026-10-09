# Burn execution exec-cd509dc67843

- ts: 2026-10-08T20:43:12Z
- lane: nvidia
- task_id: task-adc114db4f0a
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for now_iso in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f3f5eb657299be21
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21219
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-cd509dc67843"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-cd509dc67843.txt

## Output excerpt

#[cfg(test)]
mod tests_now_iso {
    use super::*;
    use std::time::{SystemTime, UNIX_EPOCH};

    #[test]
    fn now_iso_parses_success() {
        let s = now_iso();
        assert!(parse_iso8601(&s).is_ok());
    }

    #[test]
    fn now_iso_matches_system_time() {
        let now = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .expect("time before epoch")
            .as_secs();
        let parsed = parse_iso8601(&now_iso()).expect("now_iso should parse");
        assert!((parsed as i64 - now as i64).abs() <= 2);
    }

    #[test]
    fn now_iso_format_correct() {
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
    fn now_iso_no_fractional_seconds() {
        let s = now_iso();
        assert!(!s.contains('.'));
    }

    #[test]
    fn now_iso_no_timezone_offset() {
        let s = now_iso();
        let after_time = &s[11..];
        assert!(!after_time.contains('+'));
        assert!(!after_time.contains('-'));
        assert_eq!(
            after_time.chars().filter(|c| !c.is_ascii_digit() && *c != ':').count(),
            1
        );
        assert_eq!(after_time.chars().last().unwrap(), 'Z');
    }

    #[test]
    fn now_iso_adversarial_no_panic() {
        for _ in 0..1000 {
            let result = std::panic::catch_unwind(|| now_iso());
            assert!(result.is_ok(), "now_iso panicked");
            let s = result.unwrap();
            assert!(parse_iso8601(&s).is_ok());
        }
    }
}
