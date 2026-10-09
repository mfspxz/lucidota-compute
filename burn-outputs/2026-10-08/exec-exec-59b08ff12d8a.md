# Burn execution exec-59b08ff12d8a

- ts: 2026-10-08T21:05:51Z
- lane: nvidia
- task_id: task-7197eeb13014
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for now_secs in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a3516d2164bb8bfc
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16504
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-59b08ff12d8a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-59b08ff12d8a.txt

## Output excerpt

#[cfg(test)]
mod tests_now_secs {
    use super::{now_secs, now_ms, iso8601, parse_iso8601};
    use std::thread;
    use std::time::Duration;

    #[test]
    fn test_now_secs_monotonic() {
        let a = now_secs();
        thread::sleep(Duration::from_millis(10));
        let b = now_secs();
        assert!(b >= a);
        assert!(b - a <= 2);
    }

    #[test]
    fn test_now_secs_matches_now_ms() {
        let secs = now_secs();
        let ms = now_ms();
        let ms_secs = ms / 1000;
        assert!(secs == ms_secs || secs == ms_secs + 1);
    }

    #[test]
    fn test_now_secs_iso8601_roundtrip() {
        let secs = now_secs();
        let iso = iso8601(secs);
        let parsed = parse_iso8601(&iso).expect("valid iso8601");
        assert_eq!(parsed, secs);
    }

    #[test]
    fn test_now_secs_no_panic() {
        for _ in 0..1000 {
            let _ = now_secs();
        }
    }

    #[test]
    fn test_now_secs_concurrent() {
        let mut handles = vec![];
        for _ in 0..10 {
            handles.push(thread::spawn(|| {
                let mut prev = 0;
                for _ in 0..100 {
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

    #[test]
    fn test_now_secs_adversarial_hostile_caller() {
        let mut max_seen = 0u64;
        for _ in 0..5000 {
            let cur = now_secs();
            if cur < max_seen {
                assert!(max_seen - cur <= 2, "clock went backwards more than 2 seconds");
            } else {
                max_seen = cur;
            }
            assert!(cur < 4102444800 + 10 * 365 * 86400, "timestamp unreasonably far in future");
        }
    }
}
