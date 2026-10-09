# Burn execution exec-104dfa2b72e9

- ts: 2026-10-08T20:12:51Z
- lane: nvidia
- task_id: task-2250ee7e17b3
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for epoch_zero in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d4acf02d396211cf
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13241
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-104dfa2b72e9"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-104dfa2b72e9.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_epoch_zero {
    use super::{iso8601, parse_iso8601};

    #[test]
    fn epoch_zero_happy() {
        // Calls the existing `epoch_zero` helper to ensure it does not panic.
        super::epoch_zero();
    }

    #[test]
    fn iso8601_zero() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn iso8601_max_i64_boundary() {
        let max = i64::MAX;
        let s = iso8601(max);
        // ISO‑8601 UTC format is always exactly 20 characters: YYYY-MM-DDTHH:MM:SSZ
        assert_eq!(s.len(), 20);
        assert_eq!(s.as_bytes()[19], b'Z');
    }

    #[test]
    fn iso8601_min_i64_boundary() {
        let min = i64::MIN;
        let s = iso8601(min);
        assert_eq!(s.len(), 20);
        assert_eq!(s.as_bytes()[19], b'Z');
    }

    #[test]
    fn parse_rejects_invalid() {
        assert!(parse_iso8601("2026-10-08 17:00:00").is_err());
        assert!(parse_iso8601("2026-10-08T17:00:00+00:00").is_err());
        assert!(parse_iso8601("yesterday").is_err());
        assert!(parse_iso8601("2026-13-08T17:00:00Z").is_err());
        assert!(parse_iso8601("").is_err());
    }

    #[test]
    fn parse_adversarial_hostile_input() {
        // Extremely long string with embedded nulls
        let hostile = "2026-10-08T17:00:00Z".repeat(10_000) + "\0";
        assert!(parse_iso8601(&hostile).is_err());
        // Surrounding whitespace and control characters
        assert!(parse_iso8601(" \t\n2026-10-08T17:00:00Z\r").is_err());
        // Year far beyond any representable i64 timestamp
        assert!(parse_iso8601("9999999999-01-01T00:00:00Z").is_err());
    }
}
```
