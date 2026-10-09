# Burn execution exec-c00cdfb2fe2c

- ts: 2026-10-08T20:59:19Z
- lane: nvidia
- task_id: task-61bcde19f666
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for parse_iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 646c9cf0daf023e0
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12526
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c00cdfb2fe2c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c00cdfb2fe2c.txt

## Output excerpt

#[cfg(test)]
mod tests_parse_iso8601 {
    use super::*;

    #[test]
    fn happy_epoch() {
        assert_eq!(parse_iso8601("1970-01-01T00:00:00Z"), Ok(0));
    }

    #[test]
    fn happy_leap_second() {
        // se == 60 is allowed (leap second)
        assert_eq!(parse_iso8601("2026-10-08T17:00:60Z"), Ok(1791478800 + 1));
    }

    #[test]
    fn happy_max_date() {
        // Year 9999-12-31T23:59:59Z should parse without error
        match parse_iso8601("9999-12-31T23:59:59Z") {
            Ok(v) => assert!(v > 0),
            Err(e) => panic!("unexpected error: {}", e),
        }
    }

    #[test]
    fn err_bad_separator() {
        assert!(parse_iso8601("2026-10-08T17:00:00").is_err()); // missing trailing Z
    }

    #[test]
    fn err_out_of_range_month() {
        assert!(parse_iso8601("2026-13-08T17:00:00Z").is_err());
    }

    #[test]
    fn adversarial_unicode_and_null() {
        // Hostile input containing null byte and Unicode
        let bad = "2026-10-08T17:00:00Z\u{0}☃";
        assert!(parse_iso8601(bad).is_err());
    }
}
