# Burn execution exec-793595c8f74b

- ts: 2026-10-08T21:06:58Z
- lane: nvidia
- task_id: task-0eaf8a920baf
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for epoch_zero in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 11c6a6dd1c2b5d79
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 73937
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-793595c8f74b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-793595c8f74b.txt

## Output excerpt

#[cfg(test)]
mod tests_epoch_zero {
    use super::{epoch_zero, iso8601, parse_iso8601};

    #[test]
    fn test_epoch_zero_executes_without_panic() {
        epoch_zero(); // should not panic
    }

    #[test]
    fn test_iso8601_at_unix_epoch() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn test_iso8601_around_epoch() {
        assert_eq!(iso8601(-1), "1969-12-31T23:59:59Z");
        assert_eq!(iso8601(1), "1970-01-01T00:00:01Z");
    }

    #[test]
    fn test_parse_iso8601_success_at_epoch() {
        assert_eq!(parse_iso8601("1970-01-01T00:00:00Z"), Ok(0));
    }

    #[test]
    fn test_parse_iso8601_rejects_variants() {
        assert!(parse_iso8601("1970-01-01 00:00:00Z").is_err()); // space instead of T
        assert!(parse_iso8601("1970-01-01T00:00:00").is_err()); // missing Z
        assert!(parse_iso8601("1970-01-01T00:00:00z".to_ascii_lowercase()).is_err()); // lower‑case z
    }

    #[test]
    fn test_adversarial_input_does_not_panic() {
        use std::panic;

        // extremely long string
        let long = "T".repeat(10_000);
        assert!(panic::catch_unwind(|| parse_iso8601(&long)).is_ok());
        assert!(parse_iso8601(&long).is_err());

        // embedded null byte
        assert!(parse_iso8601("1970-01-01T00:00:00Z\0").is_err());

        // huge negative timestamp – ensure iso8601 does not panic
        assert!(panic::catch_unwind(|| iso8601(i64::MIN)).is_ok());
        // huge positive timestamp – same
        assert!(panic::catch_unwind(|| iso8601(i64::MAX)).is_ok());
    }
}
