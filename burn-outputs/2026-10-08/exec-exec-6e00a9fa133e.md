# Burn execution exec-6e00a9fa133e

- ts: 2026-10-08T20:30:24Z
- lane: nvidia
- task_id: task-2874191d36ff
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for parse_iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: df1d5130416b25a2
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27403
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6e00a9fa133e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6e00a9fa133e.txt

## Output excerpt

#[cfg(test)]
mod tests_parse_iso8601 {
    use super::*;

    #[test]
    fn happy_epoch_zero() {
        let ts = 0u64;
        let s = iso8601(ts);
        assert_eq!(parse_iso8601(&s), Ok(ts));
    }

    #[test]
    fn happy_known_date() {
        let ts = 1791478800u64;
        let s = iso8601(ts);
        assert_eq!(parse_iso8601(&s), Ok(ts));
    }

    #[test]
    fn happy_large_timestamp() {
        let ts = 2_000_000_000u64;
        let s = iso8601(ts);
        assert_eq!(parse_iso8601(&s), Ok(ts));
    }

    #[test]
    fn error_bad_separator() {
        assert!(parse_iso8601("2026-10-08 17:00:00Z").is_err());
    }

    #[test]
    fn error_month_out_of_range() {
        assert!(parse_iso8601("2026-00-08T17:00:00Z").is_err());
        assert!(parse_iso8601("2026-13-08T17:00:00Z").is_err());
    }

    #[test]
    fn adversarial_non_ascii_digit() {
        // Non-breaking space (U+00A0) looks like a space but is not ASCII;
        // placed where a digit is expected, causing parse failure.
        let bad = "2026-10-08T17:00:\u{00A0}0Z";
        assert!(parse_iso8601(bad).is_err());
    }
}
