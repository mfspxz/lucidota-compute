# Burn execution exec-a91cde0dbd55

- ts: 2026-10-08T20:20:30Z
- lane: nvidia
- task_id: task-ab1a0cf90f09
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for parse_iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7d00671abce03174
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14109
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a91cde0dbd55"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a91cde0dbd55.txt

## Output excerpt

#[cfg(test)]
mod tests_parse_iso8601 {
    use super::*;

    #[test]
    fn parse_min_valid() {
        assert!(matches!(parse_iso8601("0001-01-01T00:00:00Z"), Ok(_)));
    }

    #[test]
    fn parse_max_valid() {
        assert!(matches!(parse_iso8601("9999-12-31T23:59:60Z"), Ok(_)));
    }

    #[test]
    fn parse_leap_day() {
        assert!(matches!(parse_iso8601("2000-02-29T00:00:00Z"), Ok(_)));
    }

    #[test]
    fn parse_invalid_month() {
        assert!(parse_iso8601("2026-00-08T17:00:00Z").is_err());
    }

    #[test]
    fn parse_invalid_separator() {
        assert!(parse_iso8601("2026/10/08T17:00:00Z").is_err());
    }

    #[test]
    fn parse_adversarial() {
        // null‑byte input
        let nulls = std::str::from_utf8(&[0u8; 30]).unwrap();
        assert!(parse_iso8601(nulls).is_err());
        // overly long string
        let long = "A".repeat(100);
        assert!(parse_iso8601(&long).is_err());
        // trailing newline
        assert!(parse_iso8601("2026-10-08T17:00:00Z\n").is_err());
    }
}
