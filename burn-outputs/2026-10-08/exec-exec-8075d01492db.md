# Burn execution exec-8075d01492db

- ts: 2026-10-08T21:12:36Z
- lane: nvidia
- task_id: task-98b7b86c5efc
- kind: testgen_rs (round 16)
- objective: generate 6 unit tests for now_ms in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 97b706c2be7f7c66
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 26562
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8075d01492db"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8075d01492db.txt

## Output excerpt

#[cfg(test)]
mod tests_now_ms {
    use super::*;
    use std::time::{SystemTime, UNIX_EPOCH, Duration};
    use std::thread;
    use std::panic;

    #[test]
    fn now_ms_monotonic_single_thread() {
        let first = now_ms();
        let second = now_ms();
        assert!(second >= first, "now_ms should not go backwards");
    }

    #[test]
    fn now_ms_within_system_time_tolerance() {
        let sys = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .expect("system time before UNIX_EPOCH")
            .as_millis() as u64;
        let got = now_ms();
        let diff = if got > sys { got - sys } else { sys - got };
        assert!(
            diff <= 10,
            "now_ms deviated from SystemTime by more than 10ms: {} vs {}",
            got,
            sys
        );
    }

    #[test]
    fn now_ms_increases_after_sleep() {
        let before = now_ms();
        thread::sleep(Duration::from_millis(50));
        let after = now_ms();
        assert!(
            after >= before + 40,
            "now_ms did not advance sufficiently after sleep: {} -> {}",
            before,
            after
        );
    }

    #[test]
    fn now_ms_does_not_panic() {
        let result = panic::catch_unwind(|| now_ms());
        assert!(result.is_ok(), "now_ms should never panic");
    }

    #[test]
    fn now_ms_concurrent_no_panic() {
        let handles: Vec<_> = (0..8)
            .map(|_| {
                thread::spawn(|| {
                    for _ in 0..100 {
                        let _ = panic::catch_unwind(|| now_ms());
                    }
                })
            })
            .collect();
        for h in handles {
            h.join().expect("thread panicked");
        }
    }

    #[test]
    fn now_ms_adversarial_thread_stress() {
        const ITERS: u32 = 500;
        let barrier = Arc::new(Barrier::new(num_cpus::get()));
        let mut handles = Vec::new();
        for _ in 0..num_cpus::get() * 2 {
            let b = barrier.clone();
            handles.push(thread::spawn(move || {
                b.wait();
                let mut prev = 0u64;
                for _ in 0..ITERS {
                    let cur = now_ms();
                    if cur < prev {
                        panic!("now_ms went backwards: {} < {}", cur, prev);
                    }
                    prev = cur;
                }
            }));
        }
        for h in handles {
            h.join().expect("adversarial test panicked");
        }
    }
}
