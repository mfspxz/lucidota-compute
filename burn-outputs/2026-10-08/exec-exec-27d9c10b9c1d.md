# Burn execution exec-27d9c10b9c1d

- ts: 2026-10-08T20:21:26Z
- lane: nvidia
- task_id: task-8046c1f9ed9d
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9335169ccd228d02
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15964
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-27d9c10b9c1d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-27d9c10b9c1d.txt

## Output excerpt

#[cfg(test)]
mod tests_iso8601 {
    use super::*;

    #[test]
    fn epoch_zero() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn one_second_after_epoch() {
        assert_eq!(iso8601(1), "1970-01-01T00:00:01Z");
    }

    #[test]
    fn max_seconds_boundary() {
        let s = iso8601(u64::MAX);
        assert_eq!(s.len(), 20);
        assert_eq!(s.as_bytes()[4], b'-');
        assert_eq!(s.as_bytes()[7], b'-');
        assert_eq!(s.as_bytes()[10], b'T');
        assert_eq!(s.as_bytes()[13], b':');
        assert_eq!(s.as_bytes()[16], b':');
        assert_eq!(s.as_bytes()[19], b'Z');
        let year: i64 = s[0..4].parse().unwrap();
        assert!(year > 0);
    }

    #[test]
    fn output_has_no_spaces() {
        let s = iso8601(1234567890);
        assert!(!s.contains(' '));
    }

    #[test]
    fn output_ends_with_Z() {
        let s = iso8601(987654321);
        assert!(s.ends_with('Z'));
    }

    #[test]
    fn hostile_caller_max_input_does_not_panic() {
        let result = std::panic::catch_unwind(|| iso8601(u64::MAX));
        assert!(result.is_ok());
    }
}
