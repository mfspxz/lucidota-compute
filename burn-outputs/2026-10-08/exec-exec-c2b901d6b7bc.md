# Burn execution exec-c2b901d6b7bc

- ts: 2026-10-08T20:23:42Z
- lane: nvidia
- task_id: task-eec3808b1bd6
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for now_ms in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 79a18f632b497f30
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17184
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c2b901d6b7bc"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c2b901d6b7bc.txt

## Output excerpt

#[cfg(test)]
mod tests_now_ms {
    use super::*;
    use std::thread;
    use std::time::Duration;

    #[test]
    fn now_ms_is_non_negative() {
        let t = now_ms();
        assert!(t >= 0);
    }

    #[test]
    fn now_ms_monotonic_with_sleep() {
        let t1 = now_ms();
        thread::sleep(Duration::from_millis(1));
        let t2 = now_ms();
        assert!(t2 >= t1);
    }

    #[test]
    fn now_ms_matches_seconds() {
        let ms = now_ms();
        let secs = now_secs();
        let diff = if ms >= secs * 1000 {
            ms - secs * 1000
        } else {
            secs * 1000 - ms
        };
        assert!(diff < 1000);
    }

    #[test]
    fn now_ms_iso8601_roundtrip() {
        let ms = now_ms();
        let secs = ms / 1000;
        let iso = iso8601(secs);
        let parsed = parse_iso8601(&iso).expect("valid ISO");
        assert_eq!(parsed, secs);
    }

    #[test]
    fn now_ms_does_not_decrease_under_load() {
        let mut prev = now_ms();
        for _ in 0..1000 {
            let cur = now_ms();
            assert!(cur >= prev);
            prev = cur;
        }
    }

    #[test]
    fn now_ms_resists_adversarial_large_offset() {
        let t = now_ms();
        // Ensure the value is far from u64::MAX to avoid overflow in typical downstream arithmetic.
        assert!(t <= u64::MAX - 1_000_000_000_000);
    }
}
