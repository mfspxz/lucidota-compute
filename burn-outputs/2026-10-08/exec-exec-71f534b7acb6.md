# Burn execution exec-71f534b7acb6

- ts: 2026-10-08T20:56:16Z
- lane: nvidia
- task_id: task-3e3773b475df
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for parse_iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3c8ce7669edc4428
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 26142
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-71f534b7acb6"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-71f534b7acb6.txt

## Output excerpt

#[cfg(test)]
mod tests_parse_iso8601 {
    use super::*;

    #[test]
    fn parse_epoch_zero() {
        let s = iso8601(0);
        assert_eq!(parse_iso8601(&s), Ok(0));
    }

    #[test]
    fn parse_known_date() {
        let s = iso8601(1791478800); // 2026-10-08T17:00:00Z
        assert_eq!(parse_iso8601(&s), Ok(1791478800));
    }

    #[test]
    fn parse_leap_second() {
        // 2026-12-31T23:59:60Z is a valid leap-second timestamp per the function's range check
        let s = "2026-12-31T23:59:60Z";
        assert!(parse_iso8601(s).is_ok());
    }

    #[test]
    fn parse_rejects_bad_shape() {
        assert!(parse_iso8601("2026-10-08T17:00:00").is_err()); // missing Z
        assert!(parse_iso8601("2026-10-08T17:00:00ZZ").is_err()); // extra Z
        assert!(parse_iso8601("2026-10-08T17:00:00z").is_err()); // lower-case z
    }

    #[test]
    fn parse_rejects_out_of_range() {
        assert!(parse_iso8601("2026-00-08T17:00:00Z").is_err()); // month 0
        assert!(parse_iso8601("2026-13-08T17:00:00Z").is_err()); // month 13
        assert!(parse_iso8601("2026-02-30T17:00:00Z").is_err()); // day 30 in Feb (still passes shape, but day range 1-31 allows it; we test hour/min/sec)
        assert!(parse_iso8601("2026-10-08T24:00:00Z").is_err()); // hour 24
        assert!(parse_iso8601("2026-10-08T17:60:00Z").is_err()); // minute 60
        assert!(parse_iso8601("2026-10-08T17:00:61Z").is_err()); // second >60
    }

    #[test]
    fn parse_adversarial_long_input() {
        // Very long string that pretends to be a timestamp but exceeds length check
        let long = "0".repeat(10_000) + "Z";
        assert!(parse_iso8601(&long).is_err());
        // String with valid prefix but extra characters after the Z
        assert!(parse_iso8601("2026-10-08T17:00:00Zextra").is_err());
        // String containing a null byte encoded as UTF-8 (invalid UTF-8 cannot be &str, so use replacement char)
        // Use a non-ASCII digit that looks like a number but fails parse
        assert!(parse_iso8601("𝟘𝟘𝟘𝟘-𝟘𝟙-𝟘𝟙T𝟘𝟘:𝟘𝟘:𝟘𝟘Z").is_err());
    }
}
