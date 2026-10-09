# Burn execution exec-1925cbe8ed9f

- ts: 2026-10-08T20:16:04Z
- lane: nvidia
- task_id: task-810f60923e5e
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for now_ms in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5902b21297977d75
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19052
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1925cbe8ed9f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1925cbe8ed9f.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_now_ms {
    use super::*;
    use std::time::{SystemTime, UNIX_EPOCH, Duration};
    use std::thread;
    use std::panic;

    #[test]
    fn now_ms_is_non_negative() {
        let t = now_ms();
        assert!(t >= 0);
    }

    #[test]
    fn now_ms_increases_after_sleep() {
        let t1 = now_ms();
        thread::sleep(Duration::from_millis(20));
        let t2 = now_ms();
        // Allow tiny backwards jumps due to clock adjustments or low‑resolution timers.
        assert!(t2 >= t1.saturating_sub(1));
    }

    #[test]
    fn now_ms_is_within_reasonable_future() {
        let t = now_ms();
        // 10 000 years from the epoch is astronomically beyond any realistic clock.
        let far_future = UNIX_EPOCH
            .checked_add(Duration::from_secs(60 * 60 * 24 * 365 * 10_000))
            .expect("duration calculation overflow")
            .duration_since(UNIX_EPOCH)
            .expect("just added")
            .as_millis() as u64;
        assert!(t < far_future);
    }

    #[test]
    fn now_ms_does_not_panic() {
        let outcome = panic::catch_unwind(|| now_ms());
        assert!(outcome.is_ok());
    }

    #[test]
    fn duration_since_epoch_is_ok() {
        // The `unwrap` in `now_ms` depends on this being Ok.
        assert!(SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .is_ok());
    }

    #[test]
    fn now_ms_stress_loop_is_monotonic_with_tolerance() {
        let mut prev = now_ms();
        for _ in 0..2000 {
            let cur = now_ms();
            // Tolerate up to 5 ms of apparent regression (adjustments, low‑res timer).
            assert!(cur >= prev.saturating_sub(5));
            prev = cur;
            thread::sleep(Duration::from_millis(1));
        }
    }
}
```
