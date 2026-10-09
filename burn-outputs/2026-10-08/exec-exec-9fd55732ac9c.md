# Burn execution exec-9fd55732ac9c

- ts: 2026-10-08T20:30:12Z
- lane: nvidia
- task_id: task-36a57bd50edb
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for epoch_zero in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 16d8617a16a16564
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13978
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9fd55732ac9c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9fd55732ac9c.txt

## Output excerpt

#[cfg(test)]
mod tests_epoch_zero {
    use super::{iso8601, parse_iso8601, epoch_zero};

    #[test]
    fn test_epoch_zero_happy() {
        epoch_zero();
    }

    #[test]
    fn test_iso8601_boundary_min() {
        let s = iso8601(i64::MIN);
        assert!(!s.is_empty());
    }

    #[test]
    fn test_iso8601_boundary_max() {
        let s = iso8601(i64::MAX);
        assert!(!s.is_empty());
    }

    #[test]
    fn test_parse_rejects_bad_separator() {
        assert!(parse_iso8601("2026-10-08 17:00:00Z").is_err());
    }

    #[test]
    fn test_parse_rejects_invalid_month() {
        assert!(parse_iso8601("2026-13-01T00:00:00Z").is_err());
    }

    #[test]
    fn test_adversarial_embedded_null() {
        // Hostile input containing a null byte to stress parsing logic
        let mut s = String::from("2026-10-08T17:00:00");
        s.push('\0');
        s.push('Z');
        assert!(parse_iso8601(&s).is_err());
    }
}
