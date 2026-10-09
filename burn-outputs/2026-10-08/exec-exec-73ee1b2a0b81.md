# Burn execution exec-73ee1b2a0b81

- ts: 2026-10-08T20:46:23Z
- lane: nvidia
- task_id: task-955d4a22f6ea
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for parse_iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1f38b720dcb6a5e7
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16962
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-73ee1b2a0b81"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-73ee1b2a0b81.txt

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
        // 2020-06-30T23:59:60Z is a valid leap‑second timestamp
        assert!(parse_iso8601("2020-06-30T23:59:60Z").is_ok());
    }

    #[test]
    fn happy_max_date() {
        // Upper‑bound of accepted calendar fields
        assert!(parse_iso8601("9999-12-31T23:59:59Z").is_ok());
    }

    #[test]
    fn err_bad_shape() {
        assert!(parse_iso8601("2026-10-08 17:00:00").is_err()); // missing T
        assert!(parse_iso8601("2026-10-08T17:00:00+00:00").is_err()); // offset
        assert!(parse_iso8601("yesterday").is_err()); // wrong length/chars
    }

    #[test]
    fn err_out_of_range() {
        assert!(parse_iso8601("2026-13-08T17:00:00Z").is_err()); // month >12
        assert!(parse_iso8601("2026-02-30T12:00:00Z").is_err()); // day >28/29/30/31
        assert!(parse_iso8601("2026-10-08T25:00:00Z").is_err()); // hour >23
        assert!(parse_iso8601("2026-10-08T17:60:00Z").is_err()); // minute >59
        assert!(parse_iso8601("2026-10-08T17:00:61Z").is_err()); // second >60
    }

    #[test]
    fn adversarial_huge_numbers() {
        // Correct shape but absurdly large field values
        assert!(parse_iso8601("99999999-99-99T99:99:99Z").is_err());
        // Unicode look‑alikes that pass length check but break parsing
        assert!(parse_iso8601("２０２６-10-08T17:00:00Z").is_err()); // full‑width digit
    }
}
