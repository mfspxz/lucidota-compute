# Burn execution exec-a7cc94ec4929

- ts: 2026-10-08T20:39:47Z
- lane: nvidia
- task_id: task-639d4861b48b
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ccec370935f0eaef
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12451
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a7cc94ec4929"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a7cc94ec4929.txt

## Output excerpt

#[cfg(test)]
mod tests_iso8601 {
    use super::*;

    #[test]
    fn happy_epoch_zero() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn happy_known_date() {
        // 2026-10-08T17:00:00Z
        assert_eq!(iso8601(1791478800), "2026-10-08T17:00:00Z");
    }

    #[test]
    fn happy_leap_day() {
        // 2020-02-29T00:00:00Z
        assert_eq!(iso8601(1582934400), "2020-02-29T00:00:00Z");
    }

    #[test]
    fn error_bad_shape() {
        assert!(parse_iso8601("2020-02-29T00:00:00").is_err()); // missing Z
        assert!(parse_iso8601("2020-02-29T00:00:00ZZ").is_err()); // extra Z
        assert!(parse_iso8601("2020-02-29 00:00:00Z").is_err()); // wrong separators
    }

    #[test]
    fn error_out_of_range() {
        assert!(parse_iso8601("2020-13-01T00:00:00Z").is_err()); // month >12
        assert!(parse_iso8601("2020-00-01T00:00:00Z").is_err()); // month zero
        assert!(parse_iso8601("2020-01-32T00:00:00Z").is_err()); // day >31
        assert!(parse_iso8601("2020-01-01T24:00:00Z").is_err()); // hour >23
        assert!(parse_iso8601("2020-01-01T00:60:00Z").is_err()); // minute >59
        assert!(parse_iso8601("2020-01-01T00:00:61Z").is_err()); // second >60
    }

    #[test]
    fn adversarial_malformed_input() {
        // Embedded null, extreme length, and homoglyphs
        let bad = vec![0u8; 100];
        assert!(parse_iso8601(std::str::from_utf8(&bad).unwrap()).is_err());
        // Very long string with correct prefix but garbage after
        let long = "2020-01-01T00:00:00Z".to_string() + &"x".repeat(10_000);
        assert!(parse_iso8601(&long).is_err());
        // Lowercase 'z' instead of 'Z'
        assert!(parse_iso8601("2020-01-01T00:00:00z").is_err());
        // Whitespace inside
        assert!(parse_iso8601("2020-01-01T00:00:00 Z").is_err());
        // Unicode look‑alike for hyphen
        assert!(parse_iso8601("2020\u{2011}01-01T00:00:00Z").is_err());
    }
}
