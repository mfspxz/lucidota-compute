# Burn execution exec-afc6f6703b41

- ts: 2026-10-08T20:46:26Z
- lane: nvidia
- task_id: task-73960a2e9a24
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for epoch_zero in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c8794201cc1e63f5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17734
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-afc6f6703b41"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-afc6f6703b41.txt

## Output excerpt

Internal reasoning: We need six tests for epoch_zero and related functions. Three happy-path/boundary: epoch_zero call, iso8601(0), iso8601(i64::MAX) no panic. Two error-path: parse_iso8601 rejects space separator and offset. One adversarial: extremely long input to parse_iso8601 must return Err, not panic. Use only std and crate items.

```rust
#[cfg(test)]
mod tests_epoch_zero {
    use super::{epoch_zero, iso8601, parse_iso8601};

    #[test]
    fn test_epoch_zero_passes() {
        epoch_zero(); // should not panic
    }

    #[test]
    fn test_iso8601_zero() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn test_iso8601_max_i64_no_panic() {
        let _ = iso8601(i64::MAX);
    }

    #[test]
    fn test_parse_iso8601_rejects_space_separator() {
        assert!(parse_iso8601("2026-10-08 17:00:00").is_err());
    }

    #[test]
    fn test_parse_iso8601_rejects_offset() {
        assert!(parse_iso8601("2026-10-08T17:00:00+00:00").is_err());
    }

    #[test]
    fn test_adversarial_long_input() {
        let long = "T".repeat(10_000);
        assert!(parse_iso8601(&long).is_err());
    }
}
```
