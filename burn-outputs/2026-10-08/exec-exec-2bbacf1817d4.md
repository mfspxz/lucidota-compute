# Burn execution exec-2bbacf1817d4

- ts: 2026-10-08T20:52:54Z
- lane: nvidia
- task_id: task-1c5e82538ce5
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for epoch_zero in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: abc1a394a49e03cb
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15631
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2bbacf1817d4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2bbacf1817d4.txt

## Output excerpt

#[cfg(test)]
mod tests_epoch_zero {
    use super::*;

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
    fn test_parse_iso8601_valid() {
        assert_eq!(parse_iso8601("1970-01-01T00:00:00Z"), Ok(0));
        assert_eq!(parse_iso8601("2026-10-08T17:00:00Z"), Ok(1791478800));
    }

    #[test]
    fn test_parse_iso8601_error() {
        assert!(parse_iso8601("not a date").is_err());
        assert!(parse_iso8601("2026-02-30T00:00:00Z").is_err());
    }

    #[test]
    fn test_adversarial_hostile_input() {
        let mut huge = String::with_capacity(10_000);
        huge.push('a');
        huge.push_str(&"x".repeat(9_998));
        huge.push('Z');
        assert!(parse_iso8601(&huge).is_err());

        assert!(parse_iso8601("1970-01-01T00:00:00Z\0").is_err());
        assert!(parse_iso8601("🚀1970-01-01T00:00:00Z").is_err());
    }
}
