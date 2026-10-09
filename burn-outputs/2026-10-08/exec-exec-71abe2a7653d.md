# Burn execution exec-71abe2a7653d

- ts: 2026-10-08T20:27:12Z
- lane: nvidia
- task_id: task-55bc6e22bc57
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 99754dbab6b32e3f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 31989
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-71abe2a7653d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-71abe2a7653d.txt

## Output excerpt

#[cfg(test)]
mod tests_iso8601 {
    use super::*;

    #[test]
    fn test_epoch_zero() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn test_known_date() {
        // 2026-10-08T17:00:00Z
        assert_eq!(iso8601(1791478800), "2026-10-08T17:00:00Z");
    }

    #[test]
    fn test_leap_year_boundary() {
        let s = "2020-02-29T12:34:56Z";
        let secs = parse_iso8601(s).expect("valid leap day");
        assert_eq!(iso8601(secs), s);
    }

    #[test]
    fn test_parse_bad_shape() {
        assert!(parse_iso8601("2020-01-01T00:00:00").is_err()); // missing Z
        assert!(parse_iso8601("2020-01-01T00:00:00ZZ").is_err()); // extra Z
        assert!(parse_iso8601("2020-01-01 00:00:00Z").is_err()); // space instead of T
    }

    #[test]
    fn test_parse_out_of_range() {
        assert!(parse_iso8601("2020-00-01T00:00:00Z").is_err()); // month 0
        assert!(parse_iso8601("2020-01-32T00:00:00Z").is_err()); // day 32
        assert!(parse_iso8601("2020-01-01T24:00:00Z").is_err()); // hour 24
        assert!(parse_iso8601("2020-01-01T00:00:61Z").is_err()); // second 61 > leap second
    }

    #[test]
    fn test_adversarial_malformed_input() {
        // Correct length but first year digit replaced with non‑digit ASCII
        let s = "A020-01-01T00:00:00Z";
        assert!(parse_iso8601(s).is_err());
    }
}
