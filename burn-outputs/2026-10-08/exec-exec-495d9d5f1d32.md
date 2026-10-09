# Burn execution exec-495d9d5f1d32

- ts: 2026-10-08T21:00:24Z
- lane: nvidia
- task_id: task-8adc2d0fd3d8
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for now_secs in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: bc49dd3d6efaafaa
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24080
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-495d9d5f1d32"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-495d9d5f1d32.txt

## Output excerpt

#[cfg(test)]
mod tests_now_secs {
    use super::*;
    use std::time::{SystemTime, UNIX_EPOCH, Duration};

    #[test]
    fn monotonic_increase() {
        let first = now_secs();
        std::thread::sleep(Duration::from_millis(10));
        let second = now_secs();
        assert!(second >= first);
    }

    #[test]
    fn non_zero_after_epoch() {
        let t = now_secs();
        assert!(t > 0);
    }

    #[test]
    fn upper_bound_reasonable() {
        let t = now_secs();
        assert!(t < u64::MAX / 2);
    }

    #[test]
    fn duration_since_error_before_epoch() {
        let before = UNIX_EPOCH.checked_sub(Duration::new(1, 0)).expect("subtract 1 sec");
        let err = before.duration_since(UNIX_EPOCH).expect_err("should fail");
        let _ = err;
    }

    #[test]
    fn repeated_calls_no_panic() {
        for _ in 0..1000 {
            let _ = now_secs();
        }
    }

    #[test]
    fn hostile_concurrent_calls() {
        use std::thread;
        let mut handles = Vec::new();
        for _ in 0..10 {
            handles.push(thread::spawn(|| {
                let mut prev = now_secs();
                for _ in 0..50 {
                    let cur = now_secs();
                    assert!(cur >= prev);
                    prev = cur;
                }
            }));
        }
        for h in handles {
            h.join().unwrap();
        }
    }
}
