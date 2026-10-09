# Burn execution exec-dcf445323aa1

- ts: 2026-10-08T20:46:20Z
- lane: nvidia
- task_id: task-55ee9004b0ee
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0279e65b8ca8fcd9
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17641
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-dcf445323aa1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-dcf445323aa1.txt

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
        // 2026-10-08T17:00:00Z from the snippet
        assert_eq!(iso8601(1791478800), "2026-10-08T17:00:00Z");
    }

    #[test]
    fn happy_leap_year_roundtrip() {
        let s = "2020-02-29T00:00:00Z";
        let secs = parse_iso8601(s).expect("valid leap‑day timestamp");
        assert_eq!(iso8601(secs), s);
    }

    #[test]
    fn err_bad_shape() {
        assert!(parse_iso8601("2020-02-29T00:00:00").is_err()); // missing Z
        assert!(parse_iso8601("2020-02-29T00:00:00z").is_err()); // lower‑case z
        assert!(parse_iso8601("2020-02-29T00:00:00ZZ").is_err()); // extra Z
        assert!(parse_iso8601("2020-02-29 00:00:00Z").is_err()); // wrong separators
    }

    #[test]
    fn err_out_of_range() {
        // month 0, day 32, hour 24, minute 60, second 61
        for bad in &[
            "2020-00-01T00:00:00Z",
            "2020-13-01T00:00:00Z",
            "2020-01-00T00:00:00Z",
            "2020-01-32T00:00:00Z",
            "2020-01-01T24:00:00Z",
            "2020-01-01T00:60:00Z",
            "2020-01-01T00:00:60Z", // >60 (leap second allowed only 60)
        ] {
            assert!(parse_iso8601(bad).is_err(), "failed on {}", bad);
        }
    }

    #[test]
    fn adversarial_long_and_malformed() {
        // Very long string that passes length check? length !=20 => err
        let long = "2020-01-01T00:00:00Z".repeat(1000);
        assert!(parse_iso8601(&long).is_err());

        // Hostile input with embedded nulls (UTF‑8 str can't contain nul, but we can test weird unicode)
        let weird = "2020-01-01T00:00:00Z\u{fffd}";
        assert!(parse_iso8601(weird).is_err());

        // Fractional seconds – should be rejected
        assert!(parse_iso8601("2020-01-01T00:00:00.123Z").is_err());
        // Timezone offset – should be rejected
        assert!(parse_iso8601("2020-01-01T00:00:00+00:00").is_err());
        assert!(parse_iso8601("2020-01-01T00:00:00Z+01:00").is_err());
    }
}
