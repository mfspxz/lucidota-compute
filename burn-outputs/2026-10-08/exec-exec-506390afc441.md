# Burn execution exec-506390afc441

- ts: 2026-10-08T21:03:00Z
- lane: nvidia
- task_id: task-325b8eb6dc9a
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for parse_iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c5b0b86a017270d6
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 30731
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-506390afc441"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-506390afc441.txt

## Output excerpt

#[cfg(test)]
mod tests_parse_iso8601 {
    use super::*;

    #[test]
    fn happy_epoch() {
        assert_eq!(parse_iso8601("1970-01-01T00:00:00Z"), Ok(0));
    }

    #[test]
    fn happy_known() {
        assert_eq!(parse_iso8601("2026-10-08T17:00:00Z"), Ok(1791478800));
    }

    #[test]
    fn happy_leap_second() {
        // leap second allowed (seconds == 60)
        assert!(parse_iso8601("2026-12-31T23:59:60Z").is_ok());
    }

    #[test]
    fn err_month_out_of_range() {
        assert!(parse_iso8601("2026-13-01T00:00:00Z").is_err());
    }

    #[test]
    fn err_invalid_separator() {
        assert!(parse_iso8601("2026/10/08T17:00:00Z").is_err());
    }

    #[test]
    fn adversarial_extreme_values() {
        // Shape is correct but every field is out of allowed range
        assert!(parse_iso8601("9999-99-99T99:99:99Z").is_err());
    }
}
