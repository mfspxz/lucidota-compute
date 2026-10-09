# Burn execution exec-d3c1f6cc18ba

- ts: 2026-10-08T21:09:16Z
- lane: nvidia
- task_id: task-ea9d5e4a2d3d
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for parse_iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6350da03a75b78f3
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14144
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d3c1f6cc18ba"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d3c1f6cc18ba.txt

## Output excerpt

#[cfg(test)]
mod tests_parse_iso8601 {
    use super::*;

    #[test]
    fn parse_valid_epoch() {
        assert_eq!(parse_iso8601("1970-01-01T00:00:00Z"), Ok(0));
    }

    #[test]
    fn parse_leap_day() {
        assert!(parse_iso8601("2020-02-29T12:34:56Z").is_ok());
    }

    #[test]
    fn parse_leap_second() {
        assert!(parse_iso8601("2020-12-31T23:59:60Z").is_ok());
    }

    #[test]
    fn parse_invalid_shape() {
        assert!(parse_iso8601("2020-02-29 12:34:56Z").is_err());
    }

    #[test]
    fn parse_out_of_range_month() {
        assert!(parse_iso8601("2020-13-01T00:00:00Z").is_err());
    }

    #[test]
    fn parse_adversarial_long_input() {
        let long = "A".repeat(1000);
        assert!(parse_iso8601(&long).is_err());
    }
}
