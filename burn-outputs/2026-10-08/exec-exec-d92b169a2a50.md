# Burn execution exec-d92b169a2a50

- ts: 2026-10-08T20:23:43Z
- lane: nvidia
- task_id: task-489383064629
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for now_iso in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c2314c869a5b8f95
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15108
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d92b169a2a50"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d92b169a2a50.txt

## Output excerpt

#[cfg(test)]
mod tests_now_iso {
    use super::*;
    use std::time::{SystemTime, UNIX_EPOCH};

    #[test]
    fn now_iso_is_valid_iso8601() {
        let s = now_iso();
        assert_eq!(s.len(), 20);
        assert_eq!(s.as_bytes()[19], b'Z');
        assert!(parse_iso8601(&s).is_ok());
    }

    #[test]
    fn now_iso_matches_system_time_within_one_second() {
        let now = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .expect("time before epoch")
            .as_secs();
        let s = now_iso();
        let parsed = parse_iso8601(&s).expect("now_iso produced invalid ISO8601");
        assert!((parsed as i64 - now as i64).abs() <= 1);
    }

    #[test]
    fn now_iso_has_fixed_format() {
        let s = now_iso();
        let b = s.as_bytes();
        assert_eq!(b[4], b'-');
        assert_eq!(b[7], b'-');
        assert_eq!(b[10], b'T');
        assert_eq!(b[13], b':');
        assert_eq!(b[16], b':');
        assert!(!s.contains('.'));
        assert!(!s.contains('+'));
        let hyphen_count = b.iter().filter(|&&c| c == b'-').count();
        assert_eq!(hyphen_count, 2);
    }

    #[test]
    fn now_iso_never_returns_empty() {
        let s = now_iso();
        assert!(!s.is_empty());
    }

    #[test]
    fn now_iso_does_not_panic_under_repeated_calls() {
        for _ in 0..1000 {
            let _ = now_iso();
        }
    }

    #[test]
    fn adversarial_now_iso_resists_hostile_caller() {
        use std::thread;
        let mut handles = Vec::new();
        for _ in 0..10 {
            handles.push(thread::spawn(|| {
                for _ in 0..100 {
                    let s = now_iso();
                    assert!(parse_iso8601(&s).is_ok());
                }
            }));
        }
        for h in handles {
            let _ = h.join();
        }
    }
}
