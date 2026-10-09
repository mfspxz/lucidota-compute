# Burn execution exec-a76bc09cfed6

- ts: 2026-10-08T20:51:21Z
- lane: nvidia
- task_id: task-ff83d87c8388
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for known_date in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 84ff70bcf7516462
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 62621
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a76bc09cfed6"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a76bc09cfed6.txt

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
        let s = iso8601(i64::MAX);
        assert!(s.ends_with('Z'));
    }

    #[test]
    fn test_output_always_ends_with_Z() {
        let s = iso8601(1234567890);
        assert!(s.ends_with('Z'));
    }

    #[test]
    fn test_output_contains_T_separator() {
        let s = iso8601(0);
        assert!(s.contains('T'));
    }

    #[test]
    #[should_panic]
    fn test_adversarial_negative_large() {
        iso8601(i64::MIN);
    }
}
