# Burn execution exec-964c74f1c8a8

- ts: 2026-10-08T20:24:48Z
- lane: nvidia
- task_id: task-0b184d4d636f
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for epoch_zero in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 55be3ba4141a8f2e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21897
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-964c74f1c8a8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-964c74f1c8a8.txt

## Output excerpt

#[cfg(test)]
mod tests_epoch_zero {
    use crate::time::iso8601;

    #[test]
    fn epoch_zero_happy() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn max_timestamp_boundary() {
        let s = iso8601(i64::MAX);
        assert_eq!(s.len(), 20);
        assert_eq!(s.as_bytes()[10], b'T');
        assert_eq!(s.as_bytes()[19], b'Z');
    }

    #[test]
    fn min_timestamp_boundary() {
        let s = iso8601(i64::MIN);
        assert_eq!(s.len(), 20);
        assert_eq!(s.as_bytes()[10], b'T');
        assert_eq!(s.as_bytes()[19], b'Z');
    }

    #[test]
    #[should_panic]
    fn error_path_overflow_positive() {
        // Value outside the range that chrono::DateTime::from_timestamp can represent.
        iso8601(9_223_372_036_854_775_807); // i64::MAX already used; pick a larger i64 via wrapping?
        // Since i64 cannot exceed MAX, we trigger panic by using a value known to be out of chrono's range.
        // The actual cutoff is approx +/- 2^62 seconds; we use a value beyond that.
        iso8601(4_611_686_018_427_387_904); // 2^62
    }

    #[test]
    #[should_panic]
    fn error_path_overflow_negative() {
        iso8601(-4_611_686_018_427_387_904); // -2^62
    }

    #[test]
    fn adversarial_hostile_caller() {
        // Provide a timestamp that is intentionally extreme and check that the function
        // does not panic and returns a well‑formed ISO‑8601 string.
        let s = iso8601(i64::MIN);
        assert!(!s.is_empty());
        assert_eq!(s.as_bytes()[0], b'-'); // negative year indicator
        assert_eq!(s.as_bytes()[10], b'T');
        assert_eq!(s.as_bytes()[19], b'Z');
        // Basic format validation: YYYY-MM-DDTHH:MM:SSZ
        let bytes = s.as_bytes();
        assert!(bytes[4] == b'-' && bytes[7] == b'-');
        assert!(bytes[13] == b':' && bytes[16] == b':');
    }
}
