# Burn execution exec-b16493f541d5

- ts: 2026-10-08T21:15:46Z
- lane: nvidia
- task_id: task-c127a0ef1d9d
- kind: testgen_rs (round 17)
- objective: generate 6 unit tests for iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 126c1640b3cd371a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19400
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b16493f541d5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b16493f541d5.txt

## Output excerpt

#[cfg(test)]
mod tests_iso8601 {
    use super::*;

    #[test]
    fn test_epoch_zero() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
        assert_eq!(parse_iso8601("1970-01-01T00:00:00Z").unwrap(), 0);
    }

    #[test]
    fn test_leap_year_boundary() {
        let secs = 1582943999; // 2020-02-28T23:59:59Z
        assert_eq!(iso8601(secs), "2020-02-28T23:59:59Z");
        assert_eq!(parse_iso8601("2020-02-28T23:59:59Z").unwrap(), secs);
        let secs2 = 1582944000; // 2020-03-01T00:00:00Z
        assert_eq!(iso8601(secs2), "2020-03-01T00:00:00Z");
        assert_eq!(parse_iso8601("2020-03-01T00:00:00Z").unwrap(), secs2);
    }

    #[test]
    fn test_year_2000() {
        let secs = 946684800; // 2000-01-01T00:00:00Z
        assert_eq!(iso8601(secs), "2000-01-01T00:00:00Z");
        assert_eq!(parse_iso8601("2000-01-01T00:00:00Z").unwrap(), secs);
    }

    #[test]
    fn test_parse_bad_shape() {
        assert!(parse_iso8601("1970-01-01T00:00:00").is_err()); // missing Z
        assert!(parse_iso8601("1970-01-01T00:00:00z").is_err()); // lower‑case z
        assert!(parse_iso8601("1970-01-01 00:00:00Z").is_err()); // space instead of T
        assert!(parse_iso8601("1970-01-01T00:00:00ZZ").is_err()); // extra Z
    }

    #[test]
    fn test_parse_out_of_range() {
        assert!(parse_iso8601("1970-13-01T00:00:00Z").is_err()); // month >12
        assert!(parse_iso8601("1970-00-01T00:00:00Z").is_err()); // month zero
        assert!(parse_iso8601("1970-01-32T00:00:00Z").is_err()); // day >31
        assert!(parse_iso8601("1970-01-01T24:00:00Z").is_err()); // hour 24
        assert!(parse_iso8601("1970-01-01T0
