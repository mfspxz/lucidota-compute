# Burn execution exec-766da94c8555

- ts: 2026-10-08T20:24:49Z
- lane: nvidia
- task_id: task-9fed65b8ba2f
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for known_date in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: de4080100a74e728
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21287
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-766da94c8555"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-766da94c8555.txt

## Output excerpt

#[cfg(test)]
mod tests_known_date {
    use super::{iso8601, known_date};

    #[test]
    fn test_known_date() {
        known_date();
    }

    #[test]
    fn test_iso8601_epoch() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn test_iso8601_one_day() {
        assert_eq!(iso8601(86400), "1970-01-02T00:00:00Z");
    }

    #[test]
    #[should_panic]
    fn test_iso8601_negative_panics() {
        iso8601(-1);
    }

    #[test]
    #[should_panic]
    fn test_iso8601_future_out_of_range_panics() {
        // Timestamp just beyond the maximum representable date (year 9999-12-31 23:59:59 UTC)
        iso8601(253402300800);
    }

    #[test]
    #[should_panic]
    fn test_iso8601_adversarial_hostile() {
        // Hostile caller supplies the most negative i64 to provoke underflow/panic
        iso8601(i64::MIN);
    }
}
