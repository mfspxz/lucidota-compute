# Burn execution exec-563106af2f8c

- ts: 2026-10-08T20:47:21Z
- lane: nvidia
- task_id: task-a7c93fd57e0c
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for known_date in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6f9125e36535b36c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16179
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-563106af2f8c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-563106af2f8c.txt

## Output excerpt

#[cfg(test)]
mod tests_known_date {
    use super::iso8601;

    #[test]
    fn test_known_date() {
        assert_eq!(iso8601(1791478800), "2026-10-08T17:00:00Z");
    }

    #[test]
    fn test_unix_epoch() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn test_max_i64_boundary() {
        let _ = iso8601(i64::MAX);
    }

    #[test]
    #[should_panic]
    fn test_negative_timestamp_panics() {
        iso8601(-1);
    }

    #[test]
    #[should_panic]
    fn test_out_of_range_panics() {
        iso8601(i64::MAX);
    }

    #[test]
    fn test_adversarial_hostile_caller() {
        let result = iso8601(9999999999);
        assert_eq!(result.len(), 20);
        assert_eq!(result.as_bytes()[4], b'-');
        assert_eq!(result.as_bytes()[7], b'-');
        assert_eq!(result.as_bytes()[10], b'T');
        assert_eq!(result.as_bytes()[13], b':');
        assert_eq!(result.as_bytes()[16], b':');
        assert_eq!(result.as_bytes()[19], b'Z');
    }
}
