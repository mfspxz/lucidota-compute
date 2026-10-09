# Burn execution exec-a18a843d0387

- ts: 2026-10-08T20:33:27Z
- lane: nvidia
- task_id: task-407511cc5876
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for parse_iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d1b0cb28d438999a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16620
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a18a843d0387"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a18a843d0387.txt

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
        // Known leap second 2015-06-30T23:59:60Z
        assert!(parse_iso8601("2015-06-30T23:59:60Z").is_ok());
    }

    #[test]
    fn happy_max_date() {
        // 9999-12-31T23:59:59Z
        assert!(parse_iso8601("9999-12-31T23:59:59Z").is_ok());
    }

    #[test]
    fn err_bad_separator() {
        assert!(parse_iso8601("2026-10-08T17:00:00z").is_err()); // lowercase 'z' instead of 'Z'
    }

    #[test]
    fn err_out_of_range_month() {
        assert!(parse_iso8601("2026-13-01T00:00:00Z").is_err());
    }

    #[test]
    fn adversarial_embedded_null() {
        // Build a 20‑byte string with a null byte (U+0000) in the year field.
        let mut bytes = [
            0x30, 0x30, 0x30, 0x2D, // "000-"
            0x30, 0x31, 0x2D, 0x30, // "01-0"
            0x32, 0x54, 0x30, 0x30, // "2T00"
            0x3A, 0x30, 0x30, 0x3A, // ":00:"
            0x30, 0x30, 0x5A,       // "00Z"
        ];
        bytes[0] = 0x00; // replace first '0' with null
        let s = std::str::from_utf8(&bytes).expect("null byte is valid UTF-8");
        assert!(parse_iso8601(s).is_err());
    }
}
