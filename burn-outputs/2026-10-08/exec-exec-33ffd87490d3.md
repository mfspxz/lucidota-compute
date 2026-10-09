# Burn execution exec-33ffd87490d3

- ts: 2026-10-08T20:30:11Z
- lane: nvidia
- task_id: task-fb1b2d17fd21
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for now_ms in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 894c194664d11c60
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19836
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-33ffd87490d3"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-33ffd87490d3.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_now_ms {
    use super::now_ms;
    use std::time::{SystemTime, UNIX_EPOCH};
    use std::thread;

    #[test]
    fn now_ms_is_non_negative() {
        let t = now_ms();
        assert!(t >= 0);
    }

    #[test]
    fn now_ms_is_monotonic() {
        let a = now_ms();
        // Busy loop to increase likelihood of advancing the clock
        for _ in 0..1_000_000 {}
        let b = now_ms();
        assert!(b >= a);
    }

    #[test]
    fn now_ms_is_within_reasonable_bounds() {
        let now = now_ms();
        // Approximate ms for 2100-01-01T00:00:00Z
        let max_2100 = 4_102_444_800_000u64;
        assert!(
            now < max_2100,
            "timestamp seems far beyond year 2100: {}",
            now
        );
    }

    #[test]
    fn now_ms_does_not_panic_under_repeated_calls() {
        for _ in 0..10_000 {
            let _ = now_ms();
        }
    }

    #[test]
    fn now_ms_returns_u64_not_wrapping() {
        let t1 = now_ms();
        let t2 = now_ms();
        // Ensure subtraction does not underflow (i.e., t2 >= t1)
        let _ = t2.wrapping_sub(t1);
        assert!(t2 >= t1);
    }

    #[test]
    fn now_ms_adversarial_concurrent_calls() {
        let mut handles = Vec::new();
        for _ in 0..8 {
            handles.push(thread::spawn(|| {
                let mut prev = 0u64;
                for _ in 0..100 {
                    let cur = now_ms();
                    assert!(
                        cur >= prev,
                        "timestamp went backwards in thread: {} < {}",
                        cur,
                        prev
                    );
                    prev = cur;
                }
            }));
        }
        for h in handles {
            h.join().unwrap();
        }
    }
}
```
