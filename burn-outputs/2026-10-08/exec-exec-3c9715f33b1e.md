# Burn execution exec-3c9715f33b1e

- ts: 2026-10-08T20:53:48Z
- lane: nvidia
- task_id: task-ad4aac6c38dc
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for known_date in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8d69109af2a5f0e0
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15443
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3c9715f33b1e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3c9715f33b1e.txt

## Output excerpt

#[cfg(test)]
mod tests_known_date {
    use crate::{iso8601, known_date};

    #[test]
    fn happy_path_known_date_passes() {
        known_date(); // should not panic
    }

    #[test]
    fn happy_path_epoch_timestamp() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn happy_path_2038_boundary() {
        assert_eq!(iso8601(2_147_483_647), "2038-01-19T03:14:07Z");
    }

    #[test]
    fn error_path_pre_epoch_negative() {
        assert_eq!(iso8601(-31_536_000), "1968-12-31T00:00:00Z");
    }

    #[test]
    fn error_path_non_empty_output() {
        let s_min = iso8601(i64::MIN);
        let s_max = iso8601(i64::MAX);
        assert!(!s_min.is_empty() && !s_max.is_empty());
    }

    #[test]
    #[should_panic]
    fn adversarial_out_of_range_timestamp() {
        // Assuming iso8601 panics on values outside representable date range
        iso8601(i64::MAX);
    }
}
