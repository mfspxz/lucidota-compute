# Burn execution exec-d3422e3f9a8b

- ts: 2026-10-08T20:12:55Z
- lane: nvidia
- task_id: task-46bf4be76532
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for now_iso in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ef2ed89351c017e6
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20007
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d3422e3f9a8b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d3422e3f9a8b.txt

## Output excerpt

#[cfg(test)]
mod tests_now_iso {
    use super::*;
    use std::time::{SystemTime, UNIX_EPOCH};

    #[test]
    fn returns_valid_iso8601() {
        let s = now_iso();
        assert_eq!(s.len(), 20);
        assert_eq!(s.as_bytes()[4], b'-');
        assert_eq!(s.as_bytes()[7], b'-');
        assert_eq!(s.as_bytes()[10], b'T');
        assert_eq!(s.as_bytes()[13], b':');
        assert_eq!(s.as_bytes()[16], b':');
        assert_eq!(s.as_bytes()[19], b'Z');
        assert!(parse_iso8601(&s).is_ok());
    }

    #[test]
    fn parses_to_recent_time() {
        let s = now_iso();
        let parsed = parse_iso8601(&s).expect("now_iso should produce a parseable timestamp");
        let now = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .expect("time before epoch")
            .as_secs();
        let diff = if parsed > now { parsed - now } else { now - parsed };
        assert!(diff <= 2, "timestamp differs from system time by more than 2 seconds: {} vs {}", parsed, now);
    }

    #[test]
    fn string_has_expected_format() {
        let s = now_iso();
        let bytes = s.as_bytes();
        for &i in &[0, 1, 2, 3, 5, 6, 8, 9, 11, 12, 14, 15, 17, 18] {
            assert!(bytes[i].is_ascii_digit(), "non-digit at position {}: {}", i, bytes[i] as char);
        }
        assert_eq!(bytes[4], b'-');
        assert_eq!(bytes[7], b'-');
        assert_eq!(bytes
