# Burn execution exec-b7f170599c77

- ts: 2026-10-08T20:33:28Z
- lane: nvidia
- task_id: task-14413caf7d5b
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for epoch_zero in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 477346d931c03520
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16719
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b7f170599c77"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b7f170599c77.txt

## Output excerpt

#[cfg(test)]
mod tests_epoch_zero {
    use super::*;

    #[test]
    fn test_epoch_zero_passes() {
        // Should not panic; just invokes the existing assertion.
        epoch_zero();
    }

    #[test]
    fn test_iso8601_boundary_zero() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn test_iso8601_boundary_one_second() {
        assert_eq!(iso8601(1), "1970-01-01T00:00:01Z");
    }

    #[test]
    fn test_parse_iso8601_valid_known() {
        assert_eq!(parse_iso8601("2026-10-08T17:00:00Z"), Ok(1791478800));
    }

    #[test]
    fn test_parse_iso8601_rejects_invalid_separator() {
        assert!(parse_iso8601("2026-10-08 17:00:00Z").is_err());
    }

    #[test]
    fn test_parse_iso8601_rejects_extra_chars() {
        assert!(parse_iso8601("2026-10-08T17:00:00Zextra").is_err());
    }

    #[test]
    fn test_parse_iso8601_adversarial_huge_input() {
        // Hostile caller supplies an excessively long string that looks like a timestamp.
        let huge = "2026-10-08T17:00:00Z".repeat(10_000);
        assert!(parse_iso8601(&huge).is_err());
    }
}
