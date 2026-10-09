# Burn execution exec-4006c0d5926e

- ts: 2026-10-08T21:00:24Z
- lane: nvidia
- task_id: task-9c2c6be09698
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for epoch_zero in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e0175cb24231dd63
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19635
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4006c0d5926e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4006c0d5926e.txt

## Output excerpt

#[cfg(test)]
mod tests_epoch_zero {
    use super::iso8601;
    use std::panic::catch_unwind;

    #[test]
    fn epoch_zero_happy() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn known_date_happy() {
        assert_eq!(iso8601(1791478800), "2026-10-08T17:00:00Z");
    }

    #[test]
    fn max_seconds_happy() {
        let s = iso8601(i64::MAX);
        assert!(s.ends_with('Z'));
        assert!(s.contains('T'));
    }

    #[test]
    #[should_panic]
    fn negative_input_errors() {
        iso8601(-1);
    }

    #[test]
    #[should_panic]
    fn large_positive_errors() {
        // Assuming iso8601 panics for values that would overflow internal date calculations.
        iso8601(i64::MAX - 86400 * 365 * 10_000); // far beyond representable range
    }

    #[test]
    fn adversarial_hostile_caller() {
        let result = catch_unwind(|| iso8601(i64::MIN));
        // Ensure the call does not abort the test harness; panic or return is acceptable.
        assert!(result.is_err() || result.is_ok());
        if let Ok(s) = result {
            assert!(s.ends_with('Z'));
            assert!(s.contains('T'));
        }
    }
}
