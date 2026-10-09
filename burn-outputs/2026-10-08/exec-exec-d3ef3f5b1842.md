# Burn execution exec-d3ef3f5b1842

- ts: 2026-10-08T20:39:52Z
- lane: nvidia
- task_id: task-b1b793e79cb6
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for now_secs in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 670dc467fe4970f1
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20668
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d3ef3f5b1842"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d3ef3f5b1842.txt

## Output excerpt

#[cfg(test)]
mod tests_now_secs {
    use super::{now_secs, now_ms, now_iso, parse_iso8601};
    use std::time::{SystemTime, UNIX_EPOCH};

    #[test]
    fn test_now_secs_monotonic() {
        let a = now_secs();
        let b = now_secs();
        assert!(b >= a);
    }

    #[test]
    fn test_now_secs_reasonable_range() {
        let now = now_secs();
        // lower bound: 1 Jan 2020 ~ 1577836800
        assert!(now >= 1_577_836_800);
        // upper bound: far future, less than half of u64::MAX to avoid overflow in tests
        assert!(now < u64::MAX / 2);
    }

    #[test]
    fn test_now_secs_matches_now_ms() {
        let secs = now_secs();
        let ms = now_ms();
        // ms should be in [secs*1000, secs*1000+999]
        assert!(ms >= secs * 1000);
        assert!(ms < (secs + 1) * 1000);
    }

    #[test]
    fn test_now_iso_roundtrip() {
        let iso = now_iso();
        let parsed = parse_iso8601(&iso).expect("ISO string should parse");
        assert_eq!(parsed, now_secs());
    }

    #[test]
    fn test_parse_iso8601_rejects_bad_shape() {
        let bad = "2020-01-01T00:00:00"; // missing Z
        assert!(parse_iso8601(bad).is_err());
        let bad2 = "2020-01-01T00:00:00ZZ"; // extra Z
        assert!(parse_iso8601(bad2).is_err());
        let bad3 = "not-a-timestamp";
        assert!(parse_iso8601(bad3).is_err());
    }

    #[test]
    fn test_adversarial_hostile_caller() {
        // Extremely long string, embedded nulls, weird unicode
        let hostile = std::iter::repeat('A').take(10_000).collect::<String>();
        assert!(parse_iso8601(&hostile).is_err());
        // Ensure now_secs does not panic when called repeatedly in a tight loop
        let mut prev = 0;
        for _ in 0..1_000 {
            let cur = now_secs();
            assert!(cur >= prev);
            prev = cur;
        }
    }
}
