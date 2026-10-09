# Burn execution exec-351e2aac4746

- ts: 2026-10-08T20:56:31Z
- lane: nvidia
- task_id: task-f3d01891b33a
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for epoch_zero in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0eb8bdc35fbde4eb
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 38129
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-351e2aac4746"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-351e2aac4746.txt

## Output excerpt

#[cfg(test)]
mod tests_epoch_zero {
    use super::*;

    #[test]
    fn test_epoch_zero_runs() {
        epoch_zero();
    }

    #[test]
    fn test_iso8601_boundary_before_epoch() {
        assert_eq!(iso8601(-86400), "1969-12-31T00:00:00Z");
    }

    #[test]
    fn test_iso8601_boundary_after_epoch() {
        assert_eq!(iso8601(86400), "1970-01-02T00:00:00Z");
    }

    #[test]
    fn test_parse_rejects_space_separator() {
        assert!(parse_iso8601("2026-10-08 17:00:00Z").is_err());
    }

    #[test]
    fn test_parse_rejects_missing_z() {
        assert!(parse_iso8601("2026-10-08T17:00:00").is_err());
    }

    #[test]
    fn test_adversarial_null_byte() {
        let mut s = "2026-10-08T17:00:00Z".to_string();
        s.push('\0');
        assert!(parse_iso8601(&s).is_err());
    }
}
