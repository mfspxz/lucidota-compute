# Burn execution exec-4457cb24e850

- ts: 2026-10-08T20:36:40Z
- lane: nvidia
- task_id: task-a9964a7d1f60
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for epoch_zero in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 34a89d30652dd517
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14052
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4457cb24e850"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4457cb24e850.txt

## Output excerpt

#[cfg(test)]
mod tests_epoch_zero {
    use super::{iso8601, parse_iso8601, epoch_zero};

    #[test]
    fn test_epoch_zero_happy() {
        epoch_zero(); // should not panic
    }

    #[test]
    fn test_iso8601_known_date() {
        assert_eq!(iso8601(1791478800), "2026-10-08T17:00:00Z");
    }

    #[test]
    fn test_iso8601_boundary_max_i32() {
        // 2^31-1 seconds after epoch = 2038-01-19T03:14:07Z
        assert_eq!(iso8601(2_147_483_647), "2038-01-19T03:14:07Z");
    }

    #[test]
    fn test_parse_iso8601_rejects_invalid_separator() {
        assert!(parse_iso8601("2026-10-08 17:00:00Z").is_err());
    }

    #[test]
    fn test_parse_iso8601_rejects_month_overflow() {
        assert!(parse_iso8601("2026-13-08T17:00:00Z").is_err());
    }

    #[test]
    fn test_parse_iso8601_adversarial_huge_input() {
        let huge = "2026-10-08T17:00:00Z".repeat(10_000);
        assert!(parse_iso8601(&huge).is_err());
    }
}
