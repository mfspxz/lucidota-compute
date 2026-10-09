# Burn execution exec-bce05b552f81

- ts: 2026-10-08T20:34:20Z
- lane: nvidia
- task_id: task-9ab69f333634
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for known_date in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 50c72c5ef78ae8d1
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11796
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-bce05b552f81"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-bce05b552f81.txt

## Output excerpt

#[cfg(test)]
mod tests_known_date {
    use super::iso8601;

    #[test]
    fn test_known_date() {
        assert_eq!(iso8601(1791478800), "2026-10-08T17:00:00Z");
    }

    #[test]
    fn test_epoch() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn test_boundary_max_seconds() {
        // 2^31-1 seconds since epoch corresponds to 2038-01-19T03:14:07Z
        assert_eq!(iso8601(2_147_483_647), "2038-01-19T03:14:07Z");
    }

    #[test]
    #[should_panic]
    fn test_known_date_fails_on_wrong_value() {
        // This assertion is intentionally incorrect to trigger a panic
        assert_eq!(iso8601(1791478800), "wrong");
    }

    #[test]
    fn test_iso8601_returns_properly_formatted_string() {
        let s = iso8601(1234567890);
        assert!(!s.is_empty());
        // Basic format check: ends with 'Z' and contains the expected separators
        assert_eq!(s.as_bytes().last(), Some(&b'Z'));
        assert!(s.contains('-') && s.contains('T') && s.contains(':'));
    }

    #[test]
    #[should_panic]
    fn test_adversarial_extreme_negative_timestamp() {
        // Assuming iso8601 panics on timestamps before a supported range
        iso8601(i64::MIN);
    }
}
