# Burn execution exec-9e7dd7686ad0

- ts: 2026-10-08T20:53:41Z
- lane: nvidia
- task_id: task-a5d1083dcd07
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for epoch_zero in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3bccff082cca1337
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 9723
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9e7dd7686ad0"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9e7dd7686ad0.txt

## Output excerpt

#[cfg(test)]
mod tests_epoch_zero {
    use super::*;

    #[test]
    fn test_epoch_zero_happy() {
        epoch_zero(); // should not panic
    }

    #[test]
    fn test_iso8601_zero() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn test_iso8601_max_seconds_boundary() {
        let s = iso8601(i64::MAX);
        assert!(!s.is_empty());
        assert!(s.ends_with('Z'));
    }

    #[test]
    #[should_panic]
    fn test_iso8601_negative_before_epoch_panics() {
        iso8601(-1);
    }

    #[test]
    #[should_panic]
    fn test_iso8601_min_seconds_panics() {
        iso8601(i64::MIN);
    }

    #[test]
    fn test_adversarial_hostile_input_format() {
        let s = iso8601(1234567890);
        assert_eq!(s.len(), 20); // "YYYY-MM-DDTHH:MM:SSZ"
        assert!(s.contains('T'));
        assert!(s.ends_with('Z'));
        // Ensure each segment is numeric where expected
        let parts: Vec<&str> = s.split(&['-', 'T', ':'][..]).collect();
        assert_eq!(parts.len(), 5);
        for part in parts.iter().take(4) {
            assert!(part.parse::<u32>().is_ok());
        }
        assert_eq!(parts[4].trim_end_matches('Z'), "30");
    }
}
