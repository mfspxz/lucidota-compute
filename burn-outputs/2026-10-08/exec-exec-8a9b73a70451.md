# Burn execution exec-8a9b73a70451

- ts: 2026-10-08T20:31:28Z
- lane: nvidia
- task_id: task-e5ed7f3f9dd8
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for known_date in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 864b12c9fb85ecef
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 32922
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8a9b73a70451"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8a9b73a70451.txt

## Output excerpt

#[cfg(test)]
mod tests_known_date {
    use super::iso8601;

    #[test]
    fn test_known_date_happy() {
        assert_eq!(iso8601(1791478800), "2026-10-08T17:00:00Z");
    }

    #[test]
    fn test_boundary_zero() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn test_boundary_max() {
        let s = iso8601(i64::MAX);
        assert!(!s.is_empty());
        assert_eq!(s.as_bytes().get(4), Some(&b'-'));
        assert_eq!(s.as_bytes().get(10), Some(&b'T'));
        assert_eq!(s.as_bytes().get(19), Some(&b'Z'));
    }

    #[test]
    #[should_panic]
    fn test_error_negative_out_of_range() {
        // Assuming iso8601 panics for timestamps before the epoch.
        iso8601(i64::MIN);
    }

    #[test]
    fn test_error_invalid_timestamp_returns_string() {
        let s = iso8601(i64::MIN);
        assert!(!s.is_empty());
        assert_eq!(s.as_bytes().last(), Some(&b'Z'));
    }

    #[test]
    fn test_adversarial_hostile_caller() {
        // Provide a timestamp that could cause internal overflow if mis‑hand
