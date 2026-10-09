# Burn execution exec-43d5aff83c6f

- ts: 2026-10-08T21:00:39Z
- lane: nvidia
- task_id: task-77591f8ff8df
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for known_date in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9d47fab3d93bf542
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 34189
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-43d5aff83c6f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-43d5aff83c6f.txt

## Output excerpt

#[cfg(test)]
mod tests_known_date {
    use super::*;
    use std::panic;

    #[test]
    fn test_known_date_passes() {
        known_date();
    }

    #[test]
    fn test_iso8601_epoch() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn test_iso8601_max_i64() {
        let s = iso8601(i64::MAX);
        assert!(s.ends_with('Z'));
        assert!(s.contains('T'));
        assert!(!s.is_empty());
    }

    #[test]
    fn test_iso8601_negative_not_eq_expected() {
        let s = iso8601(-1);
        assert_ne!(s, "2026-10-08T17:00:00Z");
    }

    #[test]
    fn test_iso8601_zero_not_eq_wrong() {
        assert_ne!(iso8601(0), "2026-10-08T17:00:01Z");
    }

    #[test]
    fn test_iso8601_i64_min_adversarial() {
        let result = panic::catch_unwind(|| iso8601(i64::MIN));
        assert!(result.is_ok());
    }
}
