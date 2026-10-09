# Burn execution exec-7d3df992b8e7

- ts: 2026-10-08T20:57:04Z
- lane: nvidia
- task_id: task-466df7b7830b
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7589092a0d0776fe
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18994
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-7d3df992b8e7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7d3df992b8e7.txt

## Output excerpt

#[cfg(test)]
mod tests_iso8601 {
    use super::*;
    use std::panic;

    #[test]
    fn epoch_zero() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn end_of_day_1970() {
        assert_eq!(iso8601(86_399), "1970-01-01T23:59:59Z");
    }

    #[test]
    fn known_date_2021() {
        assert_eq!(iso8601(1_609_459_200), "2021-01-01T00:00:00Z");
    }

    #[test]
    fn no_panic_on_max() {
        let result = panic::catch_unwind(|| iso8601(u64::MAX));
        assert!(result.is_ok());
    }

    #[test]
    fn output_length_is_constant() {
        let s = iso8601(1_234_567_890);
        assert_eq!(s.len(), 20);
        for &secs in &[0u64, 1, 86_400, u64::MAX] {
            let s = iso8601(secs);
            assert_eq!(s.len(), 20);
        }
    }

    #[test]
    fn monotonic_increasing_seconds() {
        let mut prev = String::new();
        for secs in (0u64..).step_by(86_400).take(5) {
            let cur = iso8601(secs);
            if !prev.is_empty() {
                assert!(prev < cur, "previous: {}, current: {}", prev, cur);
            }
            prev = cur;
        }
    }
}
