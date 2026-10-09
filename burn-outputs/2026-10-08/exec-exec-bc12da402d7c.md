# Burn execution exec-bc12da402d7c

- ts: 2026-10-08T20:59:21Z
- lane: nvidia
- task_id: task-0ff4eec1d9db
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 027667cd41f1dbb6
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18014
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-bc12da402d7c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-bc12da402d7c.txt

## Output excerpt

#[cfg(test)]
mod tests_iso8601 {
    use super::*;

    #[test]
    fn iso8601_epoch_zero() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn iso8601_max_u64() {
        let s = iso8601(u64::MAX);
        assert_eq!(s.len(), 20);
        assert_eq!(&s[4..5], "-");
        assert_eq!(&s[7..8], "-");
        assert_eq!(&s[10..11], "T");
        assert_eq!(&s[13..14], ":");
        assert_eq!(&s[16..17], ":");
        assert_eq!(&s[19..20], "Z");
        let parsed = parse_iso8601(&s).expect("should parse");
        assert_eq!(parsed, u64::MAX);
    }

    #[test]
    fn iso8601_leap_day_2020() {
        assert_eq!(iso8601(1582924800), "2020-02-29T00:00:00Z");
    }

    #[test]
    fn parse_iso8601_bad_shape() {
        assert!(parse_iso8601("1970-01-01T00:00:00").is_err());
        assert!(parse_iso8601("1970-01-01T00:00:00ZZ").is_err());
        assert!(parse_iso8601("1970-01-01 00:00:00Z").is_err());
    }

    #[test]
    fn parse_iso8601_invalid_month() {
        assert!(parse_iso8601("2021-13-01T00:00:00Z").is_err());
        assert!(parse_iso8601("2021-00-01T00:00:00Z").is_err());
    }

    #[test]
    fn parse_iso8601_adversarial() {
        let long = "a".repeat(10_000);
        assert!(parse_iso8601(&long).is_err());
        let with_null = "1970-01-01T00:00:00Z\0";
        assert!(parse_iso8601(with_null).is_err());
        assert!(parse_iso8601("9999-12-31T23:59:61Z").is_err());
    }
}
