# Burn execution exec-fd28540bfafe

- ts: 2026-10-08T20:50:31Z
- lane: nvidia
- task_id: task-298c774310a7
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for now_iso in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6a83f7fbd65de6b8
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15547
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fd28540bfafe"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fd28540bfafe.txt

## Output excerpt

#[cfg(test)]
mod tests_now_iso {
    use super::*;
    use std::thread;
    use std::time::Duration;

    #[test]
    fn happy_epoch_zero_via_mock() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn happy_known_date() {
        assert_eq!(iso8601(1791478800), "2026-10-08T17:00:00Z");
    }

    #[test]
    fn happy_now_iso_matches_iso8601() {
        let secs = now_secs();
        assert_eq!(now_iso(), iso8601(secs as i64));
    }

    #[test]
    fn boundary_now_iso_length() {
        let s = now_iso();
        assert_eq!(s.len(), 20);
        let b = s.as_bytes();
        assert_eq!(b[4], b'-');
        assert_eq!(b[7], b'-');
        assert_eq!(b[10], b'T');
        assert_eq!(b[13], b':');
        assert_eq!(b[16], b':');
        assert_eq!(b[19], b'Z');
    }

    #[test]
    #[should_panic]
    fn error_iso8601_negative_out_of_range() {
        iso8601(i64::MIN);
    }

    #[test]
    fn adversarial_hostile_caller() {
        for _ in 0..1000 {
            let s = now_iso();
            assert!(!s.is_empty());
            assert_eq!(s.len(), 20);
        }
    }
}
