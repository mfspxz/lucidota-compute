# Burn execution exec-9abd9fe0660d

- ts: 2026-10-08T20:47:15Z
- lane: nvidia
- task_id: task-48924c04f3f7
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for now_iso in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 48e6632376c931fc
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13757
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9abd9fe0660d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9abd9fe0660d.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_now_iso {
    use super::*;
    use std::time::{SystemTime, UNIX_EPOCH};
    use std::env;

    #[test]
    fn returns_iso_string() {
        let s = now_iso();
        assert!(!s.is_empty());
        assert_eq!(s.as_bytes().last(), Some(&b'Z'));
        assert!(s.contains('T'));
        assert!(s.contains('-'));
    }

    #[test]
    fn matches_system_time_within_tolerance() {
        let now = now_iso();
        let now_secs = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .expect("time went backwards")
            .as_secs() as i64;
        let expected = iso8601(now_secs);
        assert_eq!(now, expected);
    }

    #[test]
    fn boundary_unix_epoch() {
        let s = now_iso();
        assert!(s >= "1970-01-01T00:00:00Z");
    }

    #[test]
    fn never_panics() {
        let _ = now_iso();
    }

    #[test]
    fn output_is_ascii() {
        let s = now_iso();
        assert!(s.as_bytes().iter().all(|&b| b.is_ascii()));
    }

    #[test]
    fn insensitive_to_timezone_env() {
        let original_tz = env::var_os("TZ");
        env::set_var("TZ", "UTC+12");
        let s1 = now_iso();
        env::set_var("TZ", "UTC-12");
        let s2 = now_iso();
        if let Some(tz) = original_tz {
            env::set_var("TZ", tz);
        } else {
            env::remove_var("TZ");
        }
        assert_eq!(s1, s2);
    }
}
```
