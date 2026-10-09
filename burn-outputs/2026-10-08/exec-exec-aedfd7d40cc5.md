# Burn execution exec-aedfd7d40cc5

- ts: 2026-10-08T20:33:36Z
- lane: nvidia
- task_id: task-04ded3edcd8f
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for now_ms in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 746c8fa17c351923
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 30936
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-aedfd7d40cc5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-aedfd7d40cc5.txt

## Output excerpt

#[cfg(test)]
mod tests_now_ms {
    use super::*;
    use std::time::{SystemTime, UNIX_EPOCH};

    #[test]
    fn now_ms_is_monotonic() {
        let first = now_ms();
        let second = now_ms();
        assert!(second >= first);
    }

    #[test]
    fn now_ms_is_in_reasonable_range() {
        let val = now_ms();
        assert!(val >= 0);
        let max_2100: u64 = (2100 - 1970) * 365 * 24 * 3600 * 1000
            + ((2100 - 1970) / 4) * 24 * 3600 * 1000;
        assert!(val <= max_2100);
    }

    #[test]
    fn now_ms_matches_now_secs() {
        let ms = now_ms();
        let secs = now_secs();
        assert!(ms / 1000 == secs || ms / 1000 == secs + 1);
    }

    #[test]
    fn now_ms_does_not_overflow_when_added() {
        let ms = now_ms();
        let day_ms = 24 * 60 * 60 * 1000;
        assert!(ms.checked_add(day_ms).is_some());
    }

    #[test]
    fn now_ms_yields_valid_iso8601() {
        let ms = now_ms();
        let secs = ms / 1000;
        let iso = iso8601(secs);
        let parsed = parse_iso8601(&iso).expect("iso8601 output should be valid");
        assert!(parsed == secs || parsed == secs + 1);
    }

    #[test]
    fn now_ms_resists_hostile_caller() {
        let mut prev = now_ms();
        let mut min = prev;
        let mut max = prev;
        for _ in 0..10_000 {
            let cur = now_ms();
            assert!(cur >= prev.saturating_sub(1));
            if cur < min { min = cur; }
            if cur > max { max = cur; }
            prev = cur;
        }
        let observed_range = max.wrapping_sub(min);
        assert!(observed_range < 5_000);
    }
}
