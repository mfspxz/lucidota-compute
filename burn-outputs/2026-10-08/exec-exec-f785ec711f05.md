# Burn execution exec-f785ec711f05

- ts: 2026-10-08T20:49:34Z
- lane: nvidia
- task_id: task-5f527f8140b1
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for parse_iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1eb310db84f33b7b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14351
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f785ec711f05"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f785ec711f05.txt

## Output excerpt

#[cfg(test)]
mod tests_parse_iso8601 {
    use super::*;

    #[test]
    fn parse_year_zero() {
        let ts = parse_iso8601("0000-01-01T00:00:00Z").expect("valid year zero");
        assert_eq!(iso8601(ts), "0000-01-01T00:00:00Z");
    }

    #[test]
    fn parse_leap_day() {
        let ts = parse_iso8601("2020-02-29T00:00:00Z").expect("valid leap day");
        assert_eq!(iso8601(ts), "2020-02-29T00:00:00Z");
    }

    #[test]
    fn parse_leap_second() {
        let ts = parse_iso8601("2020-01-01T23:59:60Z").expect("valid leap second");
        assert_eq!(iso8601(ts), "2020-01-01T23:59:60Z");
    }

    #[test]
    fn parse_bad_month() {
        assert!(parse_iso8601("2020-00-01T00:00:00Z").is_err());
    }

    #[test]
    fn parse_bad_separator() {
        assert!(parse_iso8601("2020-01-01T00;00;00Z").is_err());
    }

    #[test]
    fn parse_adversarial() {
        let long = "A".repeat(10_000);
        assert!(parse_iso8601(&long).is_err());
        assert!(parse_iso8601("2020-01-01T00:00:00Z\0").is_err());
        assert!(parse_iso8601("2020-01-01T00:00:00Z🚀").is_err());
        assert!(parse_iso8601("2020-01-01T00:00:00Zextra").is_err());
    }
}
