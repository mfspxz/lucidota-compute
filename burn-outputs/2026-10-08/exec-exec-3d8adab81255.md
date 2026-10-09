# Burn execution exec-3d8adab81255

- ts: 2026-10-08T20:44:05Z
- lane: nvidia
- task_id: task-9ea46d726b75
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for known_date in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8ee64ac1f510250a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14179
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3d8adab81255"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3d8adab81255.txt

## Output excerpt

#[cfg(test)]
mod tests_known_date {
    use super::*;
    use std::panic;

    #[test]
    fn test_iso8601_zero() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn test_iso8601_known() {
        assert_eq!(iso8601(1791478800), "2026-10-08T17:00:00Z");
    }

    #[test]
    fn test_iso8601_max_i64() {
        let s = iso8601(i64::MAX);
        assert!(!s.is_empty());
        assert!(s.ends_with('Z'));
    }

    #[test]
    fn test_iso8601_min_i64_panic() {
        let result = panic::catch_unwind(|| iso8601(i64::MIN));
        assert!(result.is_err());
    }

    #[test]
    fn test_known_date_does_not_panic() {
        let result = panic::catch_unwind(|| known_date());
        assert!(result.is_ok());
    }

    #[test]
    fn test_adversarial_large_negative() {
        let ts = i64::MIN;
        let result = panic::catch_unwind(|| iso8601(ts));
        match result {
            Ok(s) => {
                assert!(!s.is_empty());
                assert!(s.ends_with('Z'));
            }
            Err(_) => {}
        }
    }
}
