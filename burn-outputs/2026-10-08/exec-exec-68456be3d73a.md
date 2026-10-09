# Burn execution exec-68456be3d73a

- ts: 2026-10-08T20:13:00Z
- lane: nvidia
- task_id: task-1faf4703e566
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8b6338b5e8063945
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 26832
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-68456be3d73a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-68456be3d73a.txt

## Output excerpt

#[cfg(test)]
mod tests_iso8601 {
    use super::*;

    #[test]
    fn test_epoch_zero() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn test_known_date_2026_oct_08() {
        // 2026-10-08T17:00:00Z
        assert_eq!(iso8601(1791478800), "2026-10-08T17:00:00Z");
    }

    #[test]
    fn test_leap_year_boundary() {
        // 2020-02-28T23:59:59Z -> +1 sec = 2020-02-29T00:00:00Z
        let secs_before = days_to_secs(2020, 2, 28) + 23 * 3600 + 59 * 60 + 59;
        let secs_after = secs_before + 1;
        assert_eq!(iso8601(secs_before), "2020-02-28T23:59:59Z");
        assert_eq!(iso8601(secs_after), "2020-02-29T00:00:00Z");
    }

    fn days_to_secs(y: i64, m: u32, d: u32) -> u64 {
        let s = format!("{:04}-{:02}-{:02}T00:00:00Z", y, m, d);
        parse_iso8601(&s).expect("valid date")
    }

    #[test]
    fn test_parse_valid_timestamp() {
        let s = "2023-05-15T08:30:45Z";
        let expected = parse_iso8601(s).expect("should parse");
        assert_eq!(iso8601(expected), s);
    }

    #[test]
    fn test_parse_invalid_shape() {
        assert!(parse_iso8601("2023-05-15T08:30:45").is_err()); // missing Z
        assert!(parse_iso8601("2023-05-15T08:30:45ZZ").is_err()); // extra Z
        assert!(parse_iso8601("2023/05/15T08:30:45Z").is_err()); // wrong separators
    }

    #[test]
    fn test_parse_out_of_range_fields() {
        assert!(parse_iso8601("2023-13-01T00:00:00Z").is_err()); // month >12
        assert!(parse_iso8601("2023-00-01T00:00:00Z").is_err()); // month zero
        assert!(parse_iso8601("2023-02-30T00:00:00Z").is_err()); // day >28 for Feb non-leap
        assert!(parse_iso8601("2023-02-29T00:0
