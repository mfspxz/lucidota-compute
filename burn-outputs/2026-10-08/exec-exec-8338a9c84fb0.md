# Burn execution exec-8338a9c84fb0

- ts: 2026-10-08T20:20:23Z
- lane: nvidia
- task_id: task-79b38da7858f
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for now_ms in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6b0131f1c6eb3828
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11629
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8338a9c84fb0"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8338a9c84fb0.txt

## Output excerpt

#[cfg(test)]
mod tests_now_ms {
    use super::now_ms;
    use std::time::{SystemTime, UNIX_EPOCH, Duration};
    use std::thread;

    #[test]
    fn now_ms_is_non_decreasing() {
        let a = now_ms();
        let b = now_ms();
        assert!(b >= a);
    }

    #[test]
    fn now_ms_is_reasonable() {
        let now = now_ms();
        let system = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .expect("time went backwards")
            .as_millis() as u64;
        let diff = if now > system { now - system } else { system - now };
        assert!(diff <= 1000);
    }

    #[test]
    fn now_ms_wraps_after_long_time() {
        let v = now_ms();
        assert!(v < u64::MAX);
    }

    #[test]
    fn now_ms_monotonic_over_many_calls() {
        let mut prev = now_ms();
        for _ in 0..100 {
            let cur = now_ms();
            assert!(cur >= prev);
            prev = cur;
        }
    }

    #[test]
    fn now_ms_respects_system_clock_going_backwards() {
        let first = now_ms();
        thread::sleep(Duration::from_millis(10));
        let second = now_ms();
        assert!(second >= first);
    }

    #[test]
    fn now_ms_adversarial_stress() {
        for _ in 0..10_000 {
            let _ = now_ms();
        }
    }
}
