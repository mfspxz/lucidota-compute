# Burn execution exec-c234845c3df6

- ts: 2026-10-08T20:57:01Z
- lane: nvidia
- task_id: task-1579d3f0c78d
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for now_iso in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9f6889794ab25610
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14497
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c234845c3df6"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c234845c3df6.txt

## Output excerpt

#[cfg(test)]
mod tests_now_iso {
    use super::*;
    use std::time::{SystemTime, UNIX_EPOCH};

    #[test]
    fn matches_iso8601_now_secs() {
        let now = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .expect("time before epoch")
            .as_secs() as i64;
        assert_eq!(now_iso(), iso8601(now));
    }

    #[test]
    fn ends_with_Z() {
        let s = now_iso();
        assert!(s.ends_with('Z'));
    }

    #[test]
    fn year_not_before_1970() {
        let s = now_iso();
        let year_part = &s[0..4];
        let year: i32 = year_part.parse().expect("year should be numeric");
        assert!(year >= 1970);
    }

    #[test]
    fn contains_no_spaces() {
        let s = now_iso();
        assert!(!s.contains(' '));
    }

    #[test]
    fn contains_no_lowercase_z() {
        let s = now_iso();
        assert!(!s.contains('z'));
    }

    #[test]
    fn monotonic_non_decreasing_over_many_calls() {
        let mut prev = now_iso();
        for _ in 0..100 {
            let cur = now_iso();
            assert!(prev <= cur, "non-decreasing failed: {} > {}", prev, cur);
            prev = cur;
        }
    }
}
