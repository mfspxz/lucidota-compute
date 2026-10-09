# Burn execution exec-c0fe62601907

- ts: 2026-10-08T20:46:15Z
- lane: nvidia
- task_id: task-60874649acd2
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for now_ms in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 329f0ae5ef7ae044
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13761
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c0fe62601907"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c0fe62601907.txt

## Output excerpt

#[cfg(test)]
mod tests_now_ms {
    use super::*;
    use std::{thread, time::Duration};

    #[test]
    fn now_ms_is_non_decreasing() {
        let a = now_ms();
        let b = now_ms();
        assert!(b >= a);
    }

    #[test]
    fn now_ms_increases_after_delay() {
        let a = now_ms();
        thread::sleep(Duration::from_millis(10));
        let b = now_ms();
        assert!(b >= a + 10);
    }

    #[test]
    fn now_ms_is_within_reasonable_bounds() {
        let now = now_ms();
        // After 2020-01-01 (~1.577e12 ms) and before 2100-01-01 (~4.102e12 ms)
        assert!(now > 1_577_836_800_000);
        assert!(now < 4_102_444_800_000);
    }

    #[test]
    fn now_ms_does_not_panic_under_repeated_calls() {
        for _ in 0..10_000 {
            let _ = now_ms(); // should not panic
        }
    }

    #[test]
    fn now_ms_returns_u64() {
        let v: u64 = now_ms();
        let _: u64 = v; // type assertion
    }

    #[test]
    fn now_ms_resists_hostile_caller() {
        let mut prev = now_ms();
        for _ in 0..200 {
            let cur = now_ms();
            // Detect unreasonable backward jumps (>1 sec) which could indicate a hostile or faulty system
            if cur < prev.saturating_sub(1_000) {
                panic!("timestamp moved backwards >1 sec: {} -> {}", prev, cur);
            }
            prev = cur;
        }
    }
}
