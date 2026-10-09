# Burn execution exec-2b7acbc6cd22

- ts: 2026-10-08T20:47:31Z
- lane: nvidia
- task_id: task-5fdf01e1064c
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for now_secs in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9a59696f4c8e25e8
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 32738
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2b7acbc6cd22"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2b7acbc6cd22.txt

## Output excerpt

#[cfg(test)]
mod tests_now_secs {
    use super::*;
    use std::time::{SystemTime, UNIX_EPOCH};
    use std::thread;
    use std::panic;

    #[test]
    fn returns_non_zero_after_epoch() {
        let now = now_secs();
        assert!(now > 0);
    }

    #[test]
    fn monotonic_increasing() {
        let a = now_secs();
        thread::sleep(thread::time::Duration::from_millis(10));
        let b = now_secs();
        assert!(b >= a);
    }

    #[test]
    fn matches_system_time_within_one_second() {
        let now = SystemTime::now();
        let dur = now.duration_since(UNIX_EPOCH).expect("time before epoch");
        let expected = dur.as_secs();
        let actual = now_secs();
        let diff = if actual >= expected { actual - expected } else { expected - actual };
        assert!(diff <= 1);
    }

    #[test]
    fn does_not_panic_under_normal_conditions() {
        let result = panic::catch_unwind(|| now_secs());
        assert!(result.is_ok());
    }

    #[test]
    fn system_time_before_epoch_causes_panic_in_helper() {
        fn fake_now_secs(t: SystemTime) -> u64 {
            t.duration_since(UNIX_EPOCH).unwrap().as_secs()
        }
        let early = UNIX_EPOCH - std::time::Duration::from_secs(1);
        let result = panic::catch_unwind(|| fake_now_secs(early));
        assert!(result.is_err());
    }

    #[test]
    fn adversarial_many_calls_no_panic() {
        for _ in 0..10_000 {
            let _ = now_secs();
        }
    }
}
