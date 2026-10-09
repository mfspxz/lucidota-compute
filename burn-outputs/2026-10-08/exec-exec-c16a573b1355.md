# Burn execution exec-c16a573b1355

- ts: 2026-10-08T20:56:12Z
- lane: nvidia
- task_id: task-35d916b4501d
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: bb4507264c0d8f22
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23833
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c16a573b1355"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c16a573b1355.txt

## Output excerpt

#[cfg(test)]
mod tests_iso8601 {
    use super::*;

    #[test]
    fn epoch_zero() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn leap_day_2024() {
        // 2024-02-29T12:34:56Z
        let secs = parse_iso8601("2024-02-29T12:34:56Z").expect("valid timestamp");
        assert_eq!(iso8601(secs), "2024-02-29T12:34:56Z");
    }

    #[test]
    fn max_u64_does_not_panic() {
        let s = iso8601(u64::MAX);
        assert_eq!(s.len(), 20);
        assert_eq!(s.as_bytes()[19], b'Z');
    }

    #[test]
    fn parse_bad_shape() {
        let err = parse_iso8601("2024-02-29T12:34:56").unwrap_err();
        assert!(err.contains("bad timestamp shape"));
    }

    #[test]
    fn parse_out_of_range_month() {
        let err = parse_iso8601("2024-13-01T00:00:00Z").unwrap_err();
        assert!(err.contains("timestamp out of range"));
    }

    #[test]
    fn adversarial_embedded_null_and_newline() {
        // Hostile input containing null byte and newline should be rejected
        let bad = "2024-02-29T00:00:00Z\0\n";
        let err = parse_iso8601(bad).unwrap_err();
        assert!(err.contains("bad timestamp shape") || err.contains("bad timestamp field"));
    }
}
