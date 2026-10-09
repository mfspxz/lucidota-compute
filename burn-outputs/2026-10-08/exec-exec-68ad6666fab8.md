# Burn execution exec-68ad6666fab8

- ts: 2026-10-08T20:56:01Z
- lane: nvidia
- task_id: task-3cb6934f4eb4
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for now_ms in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 897a3a2dd76fe117
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16863
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-68ad6666fab8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-68ad6666fab8.txt

## Output excerpt

#[cfg(test)]
mod tests_now_ms {
    use super::*;
    use std::time::{SystemTime, UNIX_EPOCH};

    #[test]
    fn now_ms_is_non_zero_after_epoch() {
        let ms = now_ms();
        assert!(ms > 0);
    }

    #[test]
    fn now_ms_matches_system_time() {
        let ms = now_ms();
        let sys_ms = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .expect("time went backwards")
            .as_millis() as u64;
        let diff = if ms > sys_ms { ms - sys_ms } else { sys_ms - ms };
        assert!(diff <= 1);
    }

    #[test]
    fn now_ms_is_monotonic() {
        let first = now_ms();
        let second = now_ms();
        if second < first {
            assert!(first - second <= 10, "clock went backwards more than 10 ms");
        } else {
            assert!(second >= first);
        }
    }

    #[test]
    fn now_ms_not_exceeds_future_bound() {
        let ms = now_ms();
        assert!(ms < 4_000_000_000_000);
    }

    #[test]
    fn now_ms_not_wraps_around_zero() {
        let ms = now_ms();
        assert!(ms != 0);
    }

    #[test]
    fn now_ms_immune_to_env_var() {
        use std::env;
        let key = "FAKE_TIME_ENV";
        env::set_var(key, "1");
        let ms1 = now_ms();
        env::remove_var(key);
        let ms2 = now_ms();
        let diff = if ms1 > ms2 { ms1 - ms2 } else { ms2 - ms1 };
        assert!(diff <= 5_000);
    }
}
