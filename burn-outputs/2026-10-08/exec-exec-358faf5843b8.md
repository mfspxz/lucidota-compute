# Burn execution exec-358faf5843b8

- ts: 2026-10-08T21:10:12Z
- lane: nvidia
- task_id: task-42e30e1639d0
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for now_secs in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 995b2253254e0e07
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20180
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-358faf5843b8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-358faf5843b8.txt

## Output excerpt

#[cfg(test)]
mod tests_now_secs {
    use super::*;
    use std::time::{SystemTime, UNIX_EPOCH};
    use std::panic;

    #[test]
    fn now_secs_is_non_negative() {
        let now = now_secs();
        assert!(now >= 0);
    }

    #[test]
    fn now_secs_monotonic_in_two_calls() {
        let a = now_secs();
        let b = now_secs();
        assert!(b >= a);
    }

    #[test]
    fn now_secs_matches_systemtime() {
        let now = now_secs();
        let expected = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .expect("time before epoch")
            .as_secs();
        assert!(now <= expected + 1);
        assert!(now >= expected.saturating_sub(1));
    }

    #[test]
    fn now_secs_does_not_panic() {
        let result = panic::catch_unwind(|| now_secs());
        assert!(result.is_ok());
    }

    #[test]
    fn now_secs_within_reasonable_future() {
        let now = now_secs();
        let max_future = 4_102_444_800; // approx seconds until 2100-01-01
        assert!(now <= max_future, "now_secs returned a value far in the future: {}", now);
    }

    #[test]
    fn now_secs_resists_hostile_loop() {
        let mut prev = now_secs();
        for _ in 0..100 {
            let cur = now_secs();
            assert!(cur >= prev, "time went backwards: {} -> {}", prev, cur);
            assert!(cur <= prev + 10, "time jumped too far: {} -> {}", prev, cur);
            prev = cur;
        }
    }
}
