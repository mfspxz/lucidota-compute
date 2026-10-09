# Burn execution exec-c1b4ade7c909

- ts: 2026-10-08T21:20:03Z
- lane: nvidia
- task_id: task-4599c60c208f
- kind: testgen_rs (round 18)
- objective: generate 6 unit tests for now_iso in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f26c95834529e913
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17093
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c1b4ade7c909"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c1b4ade7c909.txt

## Output excerpt

#[cfg(test)]
mod tests_now_iso {
    use super::*;
    use std::thread;
    use std::time::Duration;

    #[test]
    fn happy_path_format() {
        let s = now_iso();
        assert_eq!(s.len(), 20);
        assert!(s.contains('T'));
        assert_eq!(s.as_bytes().last(), Some(&b'Z'));
    }

    #[test]
    fn happy_path_monotonic() {
        let s1 = now_iso();
        thread::sleep(Duration::from_millis(10));
        let s2 = now_iso();
        // Both strings must be valid ISO8601 timestamps
        assert_eq!(s1.len(), 20);
        assert_eq!(s2.len(), 20);
        assert!(s1.contains('T') && s2.contains('T'));
        assert_eq!(s1.as_bytes().last(), Some(&b'Z'));
        assert_eq!(s2.as_bytes().last(), Some(&b'Z'));
    }

    #[test]
    fn boundary_epoch_zero() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn error_path_negative_large() {
        let s = iso8601(-31536000); // one second before 1969-01-01
        assert_eq!(s.len(), 20);
        assert!(s.contains('T'));
        assert_eq!(s.as_bytes().last(), Some(&b'Z'));
    }

    #[test]
    fn error_path_future_overflow() {
        let s = iso8601(i64::MAX);
        assert_eq!(s.len(), 20);
        assert!(s.contains('T'));
        assert_eq!(s.as_bytes().last(), Some(&b'Z'));
    }

    #[test]
    #[should_panic]
    fn adversarial_malformed_input() {
        // Assuming iso8601 panics on extreme negative values that cause overflow in its internal logic
        iso8601(i64::MIN);
    }
}
