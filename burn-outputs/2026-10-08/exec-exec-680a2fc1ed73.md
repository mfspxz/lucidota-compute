# Burn execution exec-680a2fc1ed73

- ts: 2026-10-08T20:34:49Z
- lane: nvidia
- task_id: task-c5287441d34a
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for epoch_zero in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 767eda8655eb7445
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 42507
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-680a2fc1ed73"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-680a2fc1ed73.txt

## Output excerpt

#[cfg(test)]
mod tests_epoch_zero {
    use super::iso8601;

    #[test]
    fn epoch_zero_happy() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn known_date_happy() {
        assert_eq!(iso8601(1791478800), "2026-10-08T17:00:00Z");
    }

    #[test]
    fn boundary_max_happy() {
        let s = iso8601(i64::MAX);
        assert!(!s.is_empty());
        assert_eq!(s.as_bytes().last(), Some(&b'Z'));
    }

    #[test]
    #[should_panic]
    fn error_path_min_panic() {
        iso8601(i64::MIN);
    }

    #[test]
    #[should_panic]
    fn error_path_negative_panic() {
        iso8601(-1);
    }

    #[test]
    fn adversarial_large_negative() {
        let s = iso8601(i64::MIN / 2);
        assert!(!s.is_empty());
        assert_eq!(s.as_bytes().last(), Some(&b'Z'));
    }
}
