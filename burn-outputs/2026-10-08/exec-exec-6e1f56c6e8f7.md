# Burn execution exec-6e1f56c6e8f7

- ts: 2026-10-08T20:16:00Z
- lane: nvidia
- task_id: task-9744aae71b92
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for epoch_zero in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3fa2ca6efd776f26
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 9337
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6e1f56c6e8f7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6e1f56c6e8f7.txt

## Output excerpt

#[cfg(test)]
mod tests_epoch_zero {
    use super::{iso8601, parse_iso8601};

    #[test]
    fn test_epoch_zero_happy() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn test_one_second_after_epoch() {
        assert_eq!(iso8601(1), "1970-01-01T00:00:01Z");
    }

    #[test]
    fn test_one_day_boundary() {
        assert_eq!(iso8601(86400), "1970-01-02T00:00:00Z");
    }

    #[test]
    fn test_parse_invalid_separator() {
        assert!(parse_iso8601("2026-10-08 17:00:00").is_err());
    }

    #[test]
    fn test_parse_invalid_timezone_offset() {
        assert!(parse_iso8601("2026-10-08T17:00:00+00:00").is_err());
    }

    #[test]
    fn test_adversarial_long_input() {
        let long = "2026-10-08T17:00:00Z".repeat(10_000);
        assert!(parse_iso8601(&long).is_err(), "parser should reject excessively long input");
    }
}
