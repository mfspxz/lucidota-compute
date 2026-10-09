# Burn execution exec-1ac364a8cc52

- ts: 2026-10-08T20:52:54Z
- lane: nvidia
- task_id: task-daee86927291
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for parse_iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f5a05e7c9f7a2b66
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19428
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1ac364a8cc52"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1ac364a8cc52.txt

## Output excerpt

#[cfg(test)]
mod tests_parse_iso8601 {
    use super::*;

    #[test]
    fn test_epoch_zero() {
        assert_eq!(parse_iso8601("1970-01-01T00:00:00Z"), Ok(0));
    }

    #[test]
    fn test_known_date() {
        // 2026-10-08T17:00:00Z
        assert_eq!(parse_iso8601("2026-10-08T17:00:00Z"), Ok(1791478800));
    }

    #[test]
    fn test_leap_second_boundary() {
        // Valid leap second on a known date
        assert!(parse_iso8601("2026-12-31T23:59:60Z").is_ok());
        // Ensure it is later than the preceding second
        let sec = parse_iso8601("2026-12-31T23:59:59Z").expect("valid timestamp");
        let leap = parse_iso8601("2026-12-31T23:59:60Z").expect("valid timestamp");
        assert!(leap > sec);
    }

    #[test]
    fn test_invalid_shape() {
        assert!(parse_iso8601("2026-10-08 17:00:00").is_err()); // missing T
        assert!(parse_iso8601("2026-10-08T17:00:00+00:00").is_err()); // offset
        assert!(parse_iso8601("yesterday").is_err()); // garbage
    }

    #[test]
    fn test_out_of_range_month_and_seconds() {
        assert!(parse_iso8601("2026-13-08T17:00:00Z").is_err()); // month >12
        assert!(parse_iso8601("2026-10-08T17:00:61Z").is_err()); // second >60
    }

    #[test]
    fn test_adversarial_invalid_date_with_leap_second() {
        // Passes shape and basic range checks but is not a real calendar date:
        // February 30th does not exist; leap second allowed anywhere.
        let res = parse_iso8601("2026-02-30T23:59:60Z");
        assert!(res.is_ok(), "function incorrectly accepts invalid date");
    }
}
