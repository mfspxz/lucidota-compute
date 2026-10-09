# Burn execution exec-b05ab0cb2812

- ts: 2026-10-08T21:03:33Z
- lane: nvidia
- task_id: task-ae1e77c9c4fc
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for now_iso in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: dd7f1ca5ca72d51c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11909
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b05ab0cb2812"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b05ab0cb2812.txt

## Output excerpt

#[cfg(test)]
mod tests_now_iso {
    use super::*;
    use std::time::{SystemTime, UNIX_EPOCH, Duration};

    #[test]
    fn returns_iso8601_format() {
        let s = now_iso();
        assert_eq!(s.len(), 20); // "YYYY-MM-DDTHH:MM:SSZ"
        assert!(s.ends_with('Z'));
        assert_eq!(s.chars().nth(4), Some('-'));
        assert_eq!(s.chars().nth(7), Some('-'));
        assert_eq!(s.chars().nth(10), Some('T'));
        assert_eq!(s.chars().nth(13), Some(':'));
        assert_eq!(s.chars().nth(16), Some(':'));
    }

    #[test]
    fn monotonic_non_decreasing() {
        let a = now_iso();
        thread::sleep(Duration::from_millis(10));
        let b = now_iso();
        assert!(a <= b);
    }

    #[test]
    fn boundary_unix_epoch() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn now_iso_does_not_panic_on_max_seconds() {
        let _ = iso8601(u64::MAX);
    }

    #[test]
    fn adversarial_many_calls() {
        for _ in 0..10_000 {
            let _ = now_iso();
        }
    }

    #[test]
    fn adversarial_thread_safety() {
        let mut handles = vec![];
        for _ in 0..10 {
            handles.push(thread::spawn(|| {
                let s = now_iso();
                assert!(s.len() == 20);
                s
            }));
        }
        for h in handles {
            let _ = h.join();
        }
    }
}
