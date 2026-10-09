# Burn execution exec-6cfdcbd928c5

- ts: 2026-10-08T21:02:45Z
- lane: nvidia
- task_id: task-66f9e02fb1a7
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for now_ms in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9474ed92505fc6d5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24776
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6cfdcbd928c5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6cfdcbd928c5.txt

## Output excerpt

#[cfg(test)]
mod tests_now_ms {
    use super::*;
    use std::time::{Duration, Instant};

    #[test]
    fn now_ms_is_monotonic_after_sleep() {
        let t1 = now_ms();
        std::thread::sleep(Duration::from_millis(20));
        let t2 = now_ms();
        assert!(t2 >= t1);
        // Allow small clock adjustments; expect roughly the slept time
        let diff = t2 - t1;
        assert!(diff >= 10 && diff <= 40, "unexpected ms delta: {}", diff);
    }

    #[test]
    fn now_ms_tracks_instant() {
        let start_ms = now_ms();
        let start_inst = Instant::now();
        std::thread::sleep(Duration::from_millis(50));
        let end_ms = now_ms();
        let end_inst = Instant::now();
        let measured_ms = end_ms - start_ms;
        let instant_ms = end_inst.duration_since(start_inst).as_millis() as u64;
        let diff = if measured_ms > instant_ms {
            measured_ms - instant_ms
        } else {
            instant_ms - measured_ms
        };
        // Allow up to 15ms jitter from scheduling/sleep granularity
        assert!(diff <= 15, "ms mismatch: measured {} vs instant {}", measured_ms, instant_ms);
    }

    #[test]
    fn now_ms_roundtrip_iso8601() {
        let secs = now_ms() / 1000;
        let iso = iso8601(secs);
        let parsed = parse_iso8601(&iso).expect("valid ISO-8601 string");
        assert_eq!(parsed, secs);
    }

    #[test]
    fn now_ms_no_large_backward_jumps() {
        let mut prev = now_ms();
        for _ in 0..200 {
            let cur = now_ms();
            if cur < prev {
                // Accept tiny adjustments (e.g., NTP slew) but not large regressions
                assert!(prev - cur < 50, "clock moved backwards by {} ms", prev - cur);
            }
            prev = cur;
        }
    }

    #[test]
    fn now_ms_within_reasonable_bounds() {
        let ms = now_ms();
        let secs = ms / 1000;
        // Rough lower bound: 1 Jan 2020 00:00:00 UTC = 1577836800
        assert!(secs > 1_577_836_800, "timestamp too old: {}", secs);
        // Rough upper bound: 1 Jan 2100 00:00:00 UTC = 4102444800
        assert!(secs < 4_102_444_800, "timestamp too far in future: {}", secs);
    }

    #[test]
    fn now_ms_resists_hostile_polling() {
        let mut last = now_ms();
        let mut max_forward = 0u64;
        for _ in 0..50_000 {
            let cur = now_ms();
            if cur >= last {
                let delta = cur - last;
                if delta > max_forward {
                    max_forward = delta;
                }
            } else {
                // Backward jumps should be minimal (clock corrections)
                assert!(last - cur < 100, "hostile observer saw large backward jump: {} ms", last - cur);
            }
            last = cur;
        }
        // Even under aggressive polling, forward jumps should stay tiny unless the system clock changed
        assert!(max_forward < 200, "observed forward jump too large: {} ms", max_forward);
    }
}
