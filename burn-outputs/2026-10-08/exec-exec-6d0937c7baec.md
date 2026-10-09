# Burn execution exec-6d0937c7baec

- ts: 2026-10-08T20:23:48Z
- lane: nvidia
- task_id: task-4b6695631ffb
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for parse_iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d58df7c061c9a531
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18258
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6d0937c7baec"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6d0937c7baec.txt

## Output excerpt

#[cfg(test)]
mod tests_parse_iso8601 {
    use super::*;

    #[test]
    fn parse_epoch() {
        assert_eq!(parse_iso8601("1970-01-01T00:00:00Z"), Ok(0));
    }

    #[test]
    fn parse_leap_second() {
        let base = parse_iso8601("2026-10-08T17:00:00Z").expect("base timestamp");
        assert_eq!(parse_iso8601("2026-10-08T17:00:60Z"), Ok(base + 60));
    }

    #[test]
    fn parse_roundtrip_known() {
        let epoch = 1791478800; // 2026-10-08T17:00:00Z
        let s = iso8601(epoch);
        assert_eq!(parse_iso8601(&s), Ok(epoch));
    }

    #[test]
    fn parse_rejects_bad_shape() {
        assert!(parse_iso8601("2026-10-08 17:00:00Z").is_err()); // missing 'T'
        assert!(parse_iso8601("2026-10-08T17:00:00").is_err());   // missing 'Z'
    }

    #[test]
    fn parse_rejects_out_of_range() {
        assert!(parse_iso8601("2026-00-08T17:00:00Z").is_err()); // month 0
        assert!(parse_iso8601("2026-13-08T17:00:00Z").is_err()); // month 13
    }

    #[test]
    fn parse_adversarial_hostile() {
        // interior null byte
        let mut s = "2026-10-08T17:00:00Z".to_string();
        s.insert(5, '\0');
        assert!(parse_iso8601(&s).is_err());
        // extra characters after correct length
        assert!(parse_iso8601("2026-10-08T17:00:00Zextra").is_err());
        // negative year (altered length)
        assert!(parse_iso8601("-0001-01-01T00:00:00Z").is_err());
        // excessively large year (wrong length)
        assert!(parse_iso8601("9
