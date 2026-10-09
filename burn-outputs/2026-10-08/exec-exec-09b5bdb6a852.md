# Burn execution exec-09b5bdb6a852

- ts: 2026-10-08T20:21:37Z
- lane: nvidia
- task_id: task-999773aade59
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for known_date in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0fc6207bae4c4805
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22462
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-09b5bdb6a852"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-09b5bdb6a852.txt

## Output excerpt

#[cfg(test)]
mod tests_known_date {
    use std::thread;

    #[test]
    fn test_known_date_happy() {
        known_date();
    }

    #[test]
    fn test_iso8601_epoch() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn test_iso8601_boundary_max() {
        let _ = iso8601(i64::MAX);
    }

    #[test]
    #[should_panic]
    fn test_known_date_wrong_timestamp() {
        assert_eq!(iso8601(1791478801), "2026-10-08T17:00:01Z");
    }

    #[test]
    #[should_panic]
    fn test_iso8601_negative_out_of_range() {
        let _ = iso8601(i64::MIN);
    }

    #[test]
    fn test_adversarial_hostile_caller() {
        let handles: Vec<_> = (0..10).map(|_| {
            thread::spawn(|| {
                known_date();
            })
        }).collect();
        for h in handles {
            h.join().unwrap();
        }
    }
}
