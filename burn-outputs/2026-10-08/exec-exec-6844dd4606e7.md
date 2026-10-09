# Burn execution exec-6844dd4606e7

- ts: 2026-10-08T20:44:10Z
- lane: nvidia
- task_id: task-8345f9e6a414
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4eb61f3ebed05822
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24728
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6844dd4606e7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6844dd4606e7.txt

## Output excerpt

#[cfg(test)]
mod tests_iso8601 {
    use super::iso8601;

    #[test]
    fn epoch_zero() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn known_date() {
        assert_eq!(iso8601(1791478800), "2026-10-08T17:00:00Z");
    }

    #[test]
    fn max_u64_no_panic() {
        let s = iso8601(u64::MAX);
        assert!(!s.is_empty());
        assert_eq!(s.len(), 20);
        assert_eq!(s.as_bytes()[4], b'-');
        assert_eq!(s.as_bytes()[7], b'-');
        assert_eq!(s.as_bytes()[10], b'T');
        assert_eq!(s.as_bytes()[13], b':');
        assert_eq!(s.as_bytes()[16], b':');
        assert_eq!(s.as_bytes()[19], b'Z');
    }

    #[test]
    fn date_components_valid() {
        for &secs in &[0u64, 86400, 31536000, u64::MAX / 2] {
            let s = iso8601(secs);
            let mut parts = s.split(['-', 'T', ':']);
            let _y: i32 = parts.next().unwrap().parse().unwrap();
            let m: u32 = parts.next().unwrap().parse().unwrap();
            let d: u32 = parts.next().unwrap().parse().unwrap();
            assert!(m >= 1 && m <= 12);
            assert!(d >= 1 && d <= 31);
        }
    }

    #[test]
    fn time_components_valid() {
        for &secs in &[0u64, 3600, 86399, u64::MAX] {
            let s = iso8601(secs);
            let mut parts = s.split(['-', 'T', ':']);
            parts.next(); parts.next(); parts.next(); // skip date
            let h: u32 = parts.next().unwrap().parse().unwrap();
            let mi: u32 = parts.next().unwrap().parse().unwrap();
            let sec: u32 = parts.next().trim_end_matches('Z').parse().unwrap();
            assert!(h < 24);
            assert!(mi < 60);
            assert!(sec < 60);
        }
    }

    #[test]
    fn adversarial_hostile_input() {
        let secs = u64::MAX;
        let s = iso8601(secs);
        assert!(s.ends_with('Z'));
        let b = s.as_bytes();
        assert_eq!(b[4], b'-');
        assert_eq!(b[7], b'-');
        assert_eq!(b[10], b'T');
        assert_eq!(b[13], b':');
        assert_eq!(b[16], b':');
        assert_eq!(b[19], b'Z');
    }
}
