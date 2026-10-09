# Burn execution exec-fcba5c5b4cea

- ts: 2026-10-08T20:12:51Z
- lane: nvidia
- task_id: task-90b3c89ffa48
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for parse_iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 077e879e19ab37db
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14363
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fcba5c5b4cea"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fcba5c5b4cea.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_parse_iso8601 {
    use super::*;

    #[test]
    fn happy_leap_day() {
        let s = "2020-02-29T12:34:56Z";
        let secs = parse_iso8601(s).expect("valid leap‑day timestamp should parse");
        assert_eq!(iso8601(secs), s);
    }

    #[test]
    fn happy_end_of_month() {
        let s = "2021-01-31T23:59:59Z";
        let secs = parse_iso8601(s).expect("valid month‑end timestamp should parse");
        assert_eq!(iso8601(secs), s);
    }

    #[test]
    fn happy_leap_second() {
        let s = "2020-12-31T23:59:60Z";
        let secs = parse_iso8601(s).expect("valid leap‑second timestamp should parse");
        assert_eq!(iso8601(secs), s);
    }

    #[test]
    fn error_bad_month() {
        assert!(parse_iso8601("2026-13-08T17:00:00Z").is_err());
    }

    #[test]
    fn error_bad_separator() {
        // lower‑case 'z' instead of required 'Z'
        assert!(parse_iso8601("2026-10-08T17:00:00z").is_err());
    }

    #[test]
    fn adversarial_unicode_and_length() {
        // prepend a bunch of non‑ASCII characters; length ≠ 20 → error
        let junk = "😀".repeat(100);
        let s = format!("{}{}", junk, "2026-10-08T17:00:00Z");
        assert!(parse_iso8601(&s).is_err());
        // also test an embedded null byte (still a valid &str, but length ≠ 20)
        let s_with_null = format!("{}\0", "2026-10-08T17:00:00Z");
        assert!(parse_iso8601(&s_with_null).is_err());
    }
}
```
