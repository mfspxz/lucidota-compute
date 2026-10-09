# Burn execution exec-ac6aaaab2912

- ts: 2026-10-08T20:37:38Z
- lane: nvidia
- task_id: task-157a783e2b65
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 03df9af4d0ee2fc1
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20599
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ac6aaaab2912"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ac6aaaab2912.txt

## Output excerpt

#[cfg(test)]
mod tests_iso8601 {
    use super::*;

    #[test]
    fn epoch_zero() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn known_date() {
        assert_eq!(iso8601(1791478800), "2026-10-08T17:00:00Z");
    }

    #[test]
    fn one_day_boundary() {
        assert_eq!(iso8601(86400), "1970-01-02T00:00:00Z");
    }

    #[test]
    fn output_always_ends_with_z() {
        let s = iso8601(1234567890);
        assert_eq!(s.as_bytes().last(), Some(&b'Z'));
    }

    #[test]
    fn output_components_in_valid_ranges() {
        fn check(secs: u64) {
            let s = iso8601(secs);
            assert_eq!(s.len(), 20);
            assert_eq!(s.as_bytes()[10], b'T');
            let year: i32 = s[0..4].parse().unwrap();
            let month: u32 = s[5..7].parse().unwrap();
            let day: u32 = s[8..10].parse().unwrap();
            let hour: u32 = s[11..13].parse().unwrap();
            let minute: u32 = s[14..16].parse().unwrap();
            let second: u32 = s[17..19].parse().unwrap();
            assert!(month >= 1 && month <= 12);
            assert!(day >= 1 && day <= 31);
            assert!(hour < 24);
            assert!(minute < 60);
            assert!(second < 60);
            // year can be negative for dates before 1970, but that's fine.
        }
        check(0);
        check(86399);
        check(86400);
        check(1609459200); // 2021-01-01
        check(u64::MAX / 2);
    }

    #[test]
    fn adversarial_large_input_no_panic() {
        // Input that casts to a large positive i64; ensure no panic.
        let _ = iso8601(u64::MAX);
    }
}
