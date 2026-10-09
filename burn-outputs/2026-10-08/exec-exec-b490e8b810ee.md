# Burn execution exec-b490e8b810ee

- ts: 2026-10-08T20:39:54Z
- lane: nvidia
- task_id: task-73f77cec48af
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for epoch_zero in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 378ac291991a9e7f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14031
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b490e8b810ee"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b490e8b810ee.txt

## Output excerpt

#[cfg(test)]
mod tests_epoch_zero {
    use super::*;

    #[test]
    fn epoch_zero_happy() {
        epoch_zero();
    }

    #[test]
    fn iso8601_boundary() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
        assert_eq!(iso8601(1), "1970-01-01T00:00:01Z");
        assert_eq!(iso8601(i64::MIN), "-292277022657-01-27T08:29:52Z"); // checks no panic
    }

    #[test]
    fn parse_iso8601_epoch_zero() {
        assert_eq!(parse_iso8601("1970-01-01T00:00:00Z"), Ok(0));
    }

    #[test]
    fn parse_rejects_bad_separator() {
        assert!(parse_iso8601("2026-10-08 17:00:00").is_err());
        assert!(parse_iso8601("2026-10-08T17:00:00+00:00").is_err());
    }

    #[test]
    fn parse_rejects_invalid_date() {
        assert!(parse_iso8601("2026-13-08T17:00:00Z").is_err());
        assert!(parse_iso8601("2026-02-30T00:00:00Z").is_err());
    }

    #[test]
    fn adversarial_hostile_input() {
        // Embedded NULs and huge length
        let huge_nul = vec![0u8; 50_000];
        let s = std::str::from_utf8(&huge_nul).expect("UTF-8");
        assert!(parse_iso8601(s).is_err());
        // Extreme integer to ensure no overflow panic
        let _ = iso8601(i64::MAX);
        let _ = iso8601(i64::MIN);
    }
}
