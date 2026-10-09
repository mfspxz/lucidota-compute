# Burn execution exec-c654c2feeed8

- ts: 2026-10-08T20:23:55Z
- lane: nvidia
- task_id: task-63ead2a56d61
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7c6c3dc83b11a93b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 28948
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c654c2feeed8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c654c2feeed8.txt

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
    fn test_roundtrip() {
        let secs: u64 = 1_000_000_000;
        let s = iso8601(secs);
        assert_eq!(parse_iso8601(&s).ok(), Some(secs));
    }

    #[test]
    fn test_leap_year_boundary() {
        // 2020-02-28T23:59:59Z
        assert_eq!(iso8601(1582943999), "2020-02-28T23:59:59Z");
        // 2020-03-01T00:00:00Z
        assert_eq!(iso8601(1582944000), "2020-03-01T00:00:00Z");
    }

    #[test]
    fn test_parse_invalid_shape() {
        assert!(parse_iso8601("2020-01-01T00:00:00").is_err()); // missing Z
        assert!(parse_iso8601("2020-01-01T00:00:00ZZ").is_err()); // extra Z
        assert!(parse_iso8601("2020/01/01T00:00:00Z").is_err()); // wrong separator
    }

    #[test]
    fn test_parse_out_of_range() {
        // month 0
        assert!(parse_iso8601("2020-00-01T00:00:00Z").is_err());
        // day 32
        assert!(parse_iso8601("2020-01-32T00:00:00Z").is_err());
        // hour 24
        assert!(parse_iso8601("2020-01-01T24:00:00Z").is_err());
        // minute 60
        assert!(parse_iso8601("2020-01-01T00:60:00Z").is_err());
        // second 61 (invalid)
        assert!(parse_iso8601("2020-01-01T00:00:61Z").is_err());
    }

    #[test]
    fn test_adversarial_input() {
        // Very long string
        let long = "a".repeat(1000);
        assert!(parse_iso8601(&long).is_err());
        // String with null byte
        assert!(parse_iso8601("2020-01-01T00:00:00Z\0").is_err());
        // Non-ASCII
        assert!(parse_iso8601("2020-01-01T0
