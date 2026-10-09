# Burn execution exec-843beb2a75e8

- ts: 2026-10-08T20:23:48Z
- lane: nvidia
- task_id: task-f5c852411a39
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for epoch_zero in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0f2defee3f32ede4
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17311
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-843beb2a75e8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-843beb2a75e8.txt

## Output excerpt

#[cfg(test)]
mod tests_epoch_zero {
    use super::*;

    #[test]
    fn test_epoch_zero_happy() {
        epoch_zero(); // should not panic
    }

    #[test]
    fn test_iso8601_before_epoch() {
        assert_eq!(iso8601(-1), "1969-12-31T23:59:59Z");
    }

    #[test]
    fn test_iso8601_after_epoch() {
        assert_eq!(iso8601(1), "1970-01-01T00:00:01Z");
    }

    #[test]
    fn test_parse_iso8601_valid_zero() {
        assert_eq!(parse_iso8601("1970-01-01T00:00:00Z"), Ok(0));
    }

    #[test]
    fn test_parse_iso8601_rejects_space_separator() {
        assert!(parse_iso8601("2026-10-08 17:00:00Z").is_err());
    }

    #[test]
    fn test_adversarial_parse_extreme_future() {
        // Year 9999-12-31T23:59:59Z is a valid ISO‑8601 string; ensure parsing does not panic
        // and yields a non‑negative i64 value.
        let res = parse_iso8601("9999-12-31T23:59:59Z");
        assert!(res.is_ok());
        if let Ok(v) = res {
            assert!(v >= 0, "parsed timestamp should be non‑negative");
        }
    }
}
