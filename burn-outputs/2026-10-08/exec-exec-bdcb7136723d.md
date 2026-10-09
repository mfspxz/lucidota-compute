# Burn execution exec-bdcb7136723d

- ts: 2026-10-08T20:36:42Z
- lane: nvidia
- task_id: task-4f635f5a18ab
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for now_iso in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2b9ef5d0381a735f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19535
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-bdcb7136723d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-bdcb7136723d.txt

## Output excerpt

#[cfg(test)]
mod tests_now_iso {
    use super::*;
    #[test]
    fn now_iso_returns_valid_iso8601() {
        let s = now_iso();
        assert_eq!(s.len(), 20);
        assert_eq!(s.as_bytes()[19], b'Z');
        let b = s.as_bytes();
        assert_eq!(b[4], b'-');
        assert_eq!(b[7], b'-');
        assert_eq!(b[10], b'T');
        assert_eq!(b[13], b':');
        assert_eq!(b[16], b':');
        assert!(parse_iso8601(&s).is_ok());
    }

    #[test]
    fn now_iso_roundtrip_within_reasonable_bounds() {
        let s = now_iso();
        let secs = parse_iso8601(&s).expect("now_iso should parse");
        assert!(secs >= 946684800); // after 2000-01-01
        assert!(secs <= 4102444800); // before 2100-01-01
    }

    #[test]
    fn now_iso_monotonic_non_decreasing() {
        let mut prev = 0u64;
        for _ in 0..100 {
            let cur = parse_iso8601(&now_iso()).expect("should parse");
            assert!(cur >= prev, "timestamps went backwards");
            prev = cur;
        }
    }

    #[test]
    fn now_iso_not_before_year_2000() {
        let s = now_iso();
        let secs = parse_iso8601(&s).expect("should parse");
        assert!(secs >= 946684800, "timestamp before year 2000");
    }

    #[test]
    fn now_iso_not_after_year_2100() {
        let s = now_iso();
        let secs = parse_iso8601(&s).expect("should parse");
        assert!(secs <= 4102444800, "timestamp after year 2100");
    }

    #[test]
    fn now_iso_resists_hostile_caller() {
        for _ in 0..10_000 {
            let s = now_iso();
            assert_eq!(s.len(), 20);
            assert_eq!(s.as_bytes()[19], b'Z');
            assert!(parse_iso8601(&s).is_ok());
        }
    }
}
