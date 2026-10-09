# Burn execution exec-5eb290edc450

- ts: 2026-10-08T20:50:05Z
- lane: nvidia
- task_id: task-5c4416b63d6a
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for now_ms in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9eca62025148bb9c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 50130
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5eb290edc450"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5eb290edc450.txt

## Output excerpt

#[cfg(test)]
mod tests_now_ms {
    use super::*;
    use std::{thread, time::Duration};

    #[test]
    fn now_ms_is_nonzero() {
        let t = now_ms();
        assert!(t > 0, "now_ms should be after UNIX_EPOCH");
    }

    #[test]
    fn now_ms_monotonic() {
        let t1 = now_ms();
        thread::sleep(Duration::from_millis(1));
        let t2 = now_ms();
        assert!(t2 >= t1, "now_ms should not go backwards");
    }

    #[test]
    fn now_ms_reasonable_range() {
        let t = now_ms();
        let min = 1_577_836_800_000u64; // 2020-01-01
        let max = 4_102_444_800_000u64; // 2100-01-01 approx
        assert!(t >= min && t <= max, "now_ms out of expected range");
    }

    #[test]
    fn now_ms_roundtrip_with_iso8601() {
        let ms = now_ms();
        let secs = ms / 1000;
        let iso = iso8601(secs);
        let parsed = parse_iso8601(&iso).expect("iso8601 output should parse");
        assert_eq!(parsed, secs, "roundtrip via iso8601 should preserve seconds");
    }

    #[test]
    fn now_ms_rejects_malformed_input() {
        let bad = "not-a-timestamp";
        assert!(parse_iso8601(bad).is_err());
    }

    #[test]
    fn now_ms_adversarial_tampered_value() {
        let mut bad_ms = now_ms();
        bad_ms ^= 1 << 63; // flip sign bit to create a huge value
        let secs = bad_ms / 1000;
        let iso = iso8601(secs);
        assert!(parse_iso8601(&iso).is_err(), "adversarial timestamp should be rejected");
    }
}
