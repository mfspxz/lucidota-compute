# Burn execution exec-d4d421a2e6ba

- ts: 2026-10-08T20:43:11Z
- lane: nvidia
- task_id: task-ccd9b3de52e6
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for epoch_zero in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3095f95f64f97867
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17647
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d4d421a2e6ba"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d4d421a2e6ba.txt

## Output excerpt

#[cfg(test)]
mod tests_epoch_zero {
    use super::*;

    #[test]
    fn test_epoch_zero_function() {
        epoch_zero();
    }

    #[test]
    fn test_iso8601_zero() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn test_iso8601_known_date() {
        assert_eq!(iso8601(1791478800), "2026-10-08T17:00:00Z");
    }

    #[test]
    fn test_parse_rejects_missing_T() {
        assert!(parse_iso8601("2026-10-08 17:00:00Z").is_err());
    }

    #[test]
    fn test_parse_rejects_invalid_month() {
        assert!(parse_iso8601("2026-13-08T17:00:00Z").is_err());
    }

    #[test]
    fn test_adversarial_null_byte_injection() {
        let mut bad = "2026-10-08T17:00:00Z".to_string();
        bad.push('\0');
        assert!(parse_iso8601(&bad).is_err());
    }
}
