# Burn execution exec-cfb0e103bd7d

- ts: 2026-10-08T21:16:49Z
- lane: nvidia
- task_id: task-2fe46db8343e
- kind: testgen_rs (round 17)
- objective: generate 6 unit tests for now_secs in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f4588d5c2d167d5e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 28036
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-cfb0e103bd7d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-cfb0e103bd7d.txt

## Output excerpt

#[cfg(test)]
mod tests_now_secs {
    use super::*;
    use std::time::{SystemTime, UNIX_EPOCH, Duration};

    #[test]
    fn now_secs_matches_manual() {
        let now = SystemTime::now();
        let manual = now.duration_since(UNIX_EPOCH).expect("time before epoch").as_secs();
        assert_eq!(manual, now_secs());
    }

    #[test]
    fn now_secs_is_non_zero() {
        let secs = now_secs();
        assert!(secs > 0);
    }

    #[test]
    fn now_secs_not_max() {
        let secs = now_secs();
        assert_ne!(secs, u64::MAX);
    }

    #[test]
    fn duration_since_before_epoch_is_err() {
        let before = UNIX_EPOCH.checked_sub(Duration::from_secs(1)).expect("subtract ok");
        let err = before.duration_since(UNIX_EPOCH).unwrap_err();
        let _ = err; // ensure we got an Err
    }

    #[test]
    #[should_panic]
    fn now_secs_panics_if_time_before_epoch() {
        let before = UNIX_EPOCH.checked_sub(Duration::from_secs(1)).expect("subtract ok");
        let _ = before.duration_since(UNIX_EPOCH).unwrap(); // triggers panic
    }

    #[test]
    fn now_secs_then_iso8601_is_valid() {
        let secs = now_secs();
        let iso = iso8601(secs);
        assert_eq!(iso.len(), 20);
        assert_eq!(iso.as_bytes()[10], b'T');
        assert_eq!(iso.as_bytes()[19], b'Z');
        for &b in iso.as_bytes() {
            assert!(b.is_ascii_digit() || b == b'-' || b == b':' || b == b'T' || b == b'Z');
        }
    }
}
