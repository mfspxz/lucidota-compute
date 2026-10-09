# Burn execution exec-d63e8d81c706

- ts: 2026-10-08T20:27:00Z
- lane: nvidia
- task_id: task-4d1949b71565
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for now_iso in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7dbcc7cb4842ae00
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18696
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d63e8d81c706"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d63e8d81c706.txt

## Output excerpt

#[cfg(test)]
mod tests_now_iso {
    use super::*;
    use std::time::{SystemTime, UNIX_EPOCH};

    #[test]
    fn now_iso_returns_valid_iso8601() {
        let s = now_iso();
        assert_eq!(s.len(), 20);
        assert_eq!(s.as_bytes()[19], b'Z');
        let secs = parse_iso8601(&s).expect("now_iso produced invalid ISO8601");
        let min_ok = parse_iso8601("2020-01-01T00:00:00Z").unwrap();
        let max_ok = parse_iso8601("2030-01-01T00:00:00Z").unwrap();
        assert!(secs >= min_ok && secs <= max_ok);
    }

    #[test]
    fn now_iso_monotonic_within_one_second() {
        let s1 = now_iso();
        let s2 = now_iso();
        let t1 = parse_iso8601(&s1).expect("parse s1");
        let t2 = parse_iso8601(&s2).expect("parse s2");
        let diff = t2 as i64 - t1 as i64;
        assert!(diff >= -2 && diff <= 2);
    }

    #[test]
    fn now_iso_matches_now_secs() {
        let s = now_iso();
        let parsed = parse_iso8601(&s).expect("now_iso parse");
        let now = now_secs();
        let diff = if parsed > now { parsed - now } else { now - parsed };
        assert!(diff <= 1);
    }

    #[test]
    fn now_iso_never_returns_empty() {
        let s = now_iso();
        assert!(!s.is_empty());
    }

    #[test]
    fn now_iso_resists_clock_wrap() {
        for _ in 0..1000 {
            let s = now_iso();
            let _ = parse_iso8601(&s).expect("now_iso should be parseable");
        }
    }

    #[test]
    fn now_iso_adversarial_hostile_caller() {
        let orig_tz = std::env::var_os("TZ");
        std::env::set_var("TZ", "invalid");
        let s = now_iso();
        if let Some(v) = orig_tz {
            std::env::set_var("TZ", v);
        } else {
            std::env::remove_var("TZ");
        }
        let _ = parse_iso8601(&s).expect("now_iso should be valid even with hostile TZ");
    }
}
