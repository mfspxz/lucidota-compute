# Burn execution exec-64f8b7a812ae

- ts: 2026-10-08T20:27:55Z
- lane: nvidia
- task_id: task-18b50a6b3159
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for known_date in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a69bcf5e0b275302
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13588
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-64f8b7a812ae"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-64f8b7a812ae.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_known_date {
    use super::iso8601;

    #[test]
    fn test_known_date_happy_path() {
        assert_eq!(iso8601(1791478800), "2026-10-08T17:00:00Z");
    }

    #[test]
    fn test_boundary_epoch() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn test_boundary_max_i64_no_panic() {
        let _ = iso8601(i64::MAX);
    }

    #[test]
    fn test_boundary_min_i64_no_panic() {
        let _ = iso8601(i64::MIN);
    }

    #[test]
    fn test_error_wrong_timestamp() {
        assert_ne!(iso8601(1234567890), "2026-10-08T17:00:00Z");
    }

    #[test]
    fn test_error_non_utc_suffix() {
        let s = iso8601(1791478800);
        assert!(s.ends_with('Z'), "timestamp string must end with Z");
    }

    #[test]
    fn test_adversarial_extreme_negative() {
        let _ = iso8601(i64::MIN + 1);
    }
}
```
