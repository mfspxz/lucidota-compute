# Burn execution exec-ef529a531284

- ts: 2026-10-08T20:39:57Z
- lane: nvidia
- task_id: task-170a34f96e1c
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for parse_iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 54912752d25aefac
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18655
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ef529a531284"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ef529a531284.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_parse_iso8601 {
    use super::*;

    #[test]
    fn parse_epoch() {
        let expected = 0;
        let s = iso8601(expected);
        assert_eq!(parse_iso8601(&s), Ok(expected));
    }

    #[test]
    fn parse_leap_second() {
        let base = 1791478800; // 2026-10-08T17:00:00Z
        let expected = base + 60;
        let s = iso8601(expected);
        assert_eq!(parse_iso8601(&s), Ok(expected));
    }

    #[test]
    fn parse_max_date() {
        let expected = 253402300799; // 9999-12-31T23:59:59Z
        let s = iso8601(expected);
        assert_eq!(parse_iso8601(&s), Ok(expected));
    }

    #[test]
    fn parse_invalid_month() {
        assert!(parse_iso8601("2026-13-01T00:00:00Z").is_err());
    }

    #[test]
    fn parse_invalid_separator() {
        assert!(parse_iso8601("2026/10/08T17:00:00Z").is_err());
    }

    #[test]
    fn parse_adversarial_long_input() {
        let long = "A".repeat(10_000);
        assert!(parse_iso8601(&long).is_err());
    }
}
```
