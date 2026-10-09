# Burn execution exec-bfa88962f38b

- ts: 2026-10-08T21:09:23Z
- lane: nvidia
- task_id: task-8b011ba2132a
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for epoch_zero in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 65c99af4d653b667
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22173
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-bfa88962f38b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-bfa88962f38b.txt

## Output excerpt

#[cfg(test)]
mod tests_epoch_zero {
    use super::{iso8601, parse_iso8601};

    #[test]
    fn epoch_zero_does_not_panic() {
        // epoch_zero contains an assert; if it panics the test fails.
        super::epoch_zero();
    }

    #[test]
    fn iso8601_boundary_one_day() {
        assert_eq!(iso8601(86400), "1970-01-02T00:00:00Z");
    }

    #[test]
    fn parse_iso8601_roundtrip_one_day() {
        let ts = 86400;
        assert_eq!(
            parse_iso8601(&iso8601(ts)).expect("valid timestamp should parse"),
            ts
        );
    }

    #[test]
    fn parse_rejects_invalid_separator() {
        assert!(parse_iso8601("2026-10-08 17:00:00Z").is_err());
    }

    #[test]
    fn parse_rejects_extra_characters() {
        assert!(parse_iso8601("2026-10-08T17:00:00Zextra").is_err());
    }

    #[test]
    fn adversarial_extremely_long_input() {
        // Craft a hostile input: an excessively long year component.
        let long_year = "9".repeat(10_000);
        let hostile = format!("{}-01-01T00:00:00Z", long_year);
        // The function must not panic; it should return an error.
        let result = parse_iso8601(&hostile);
        assert!(
            result.is_err(),
            "Parsing an excessively long year should error, not panic"
        );
    }
}
