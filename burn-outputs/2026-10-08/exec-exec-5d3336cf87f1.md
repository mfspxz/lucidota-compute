# Burn execution exec-5d3336cf87f1

- ts: 2026-10-08T20:49:36Z
- lane: nvidia
- task_id: task-47f9b1663da8
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 82bfd1264aee3530
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20199
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5d3336cf87f1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5d3336cf87f1.txt

## Output excerpt

#[cfg(test)]
mod tests_iso8601 {
    use super::*;

    #[test]
    fn test_epoch_zero() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
        assert_eq!(parse_iso8601("1970-01-01T00:00:00Z").ok(), Some(0));
    }

    #[test]
    fn test_day_boundary() {
        let secs_before = 86400 - 1; // 1970-01-01T23:59:59Z
        assert_eq!(iso8601(secs_before), "1970-01-01T23:59:59Z");
        assert_eq!(parse_iso8601("1970-01-01T23:59:59Z").ok(), Some(secs_before));

        let secs_after = 86400; // 1970-01-02T00:00:00Z
        assert_eq!(iso8601(secs_after), "1970-01-02T00:00:00Z");
        assert_eq!(parse_iso8601("1970-01-02T00:00:00Z").ok(), Some(secs_after));
    }

    #[test]
    fn test_leap_year() {
        // 2000-02-29T12:34:56Z
        let secs = 951_827_696;
        assert_eq!(iso8601(secs), "2000-02-29T12:34:56Z");
        assert_eq!(parse_iso8601("2000-02-29T12:34:56Z").ok(), Some(secs));
    }

    #[test]
    fn test_parse_invalid_shape() {
        // missing 'Z'
        assert!(parse_iso8601("2020-01-01T00:00:00").is_err());
        // wrong length
        assert!(parse_iso8601("2020-01-01T00:00:00ZZ").is_err());
        // wrong separator
        assert!(parse_iso8601("2020/01/01T00:00:00Z").is_err());
    }

    #[test]
    fn test_parse_out_of_range() {
        // month 0
        assert!(parse_iso8601("2020-00-01T00:00:00Z").is_err());
        // month 13
        assert!(parse_iso8601("2020-13-01T00:00:00Z").is_err());
        // day 0
        assert!(parse_iso8601("2020-01-00T00:00:00Z").is_err());
        // day 32
        assert!(parse_iso8601("2020-01-32T00:00:00Z").is_err());
        // hour 24
        assert!(parse_iso8601("2020-01-01T24:00:00Z").is_err());
        // minute 60
        assert!(parse_iso8601("2020-01-01T00:60:00Z").is_err());
        // second 61 (allowed max is 60 in parse, but we treat >60 as invalid)
        assert!(parse_iso8601("2020-01-01T00:00:61Z").is_err());
    }

    #[test]
    fn test_adversarial_input() {
        // non‑ASCII digit
        assert!(parse_iso8601("2020-01-01T00:00:0aZ").is_err());
        // embedded null byte (changes length, fails shape)
        assert!(parse_iso8601("2020-01-01T00:00:00Z\0").is_err());
        // offset timezone (should be rejected)
        assert!(parse_iso8601("2020-01-01T00:00
