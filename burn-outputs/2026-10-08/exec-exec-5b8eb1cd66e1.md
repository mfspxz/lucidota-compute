# Burn execution exec-5b8eb1cd66e1

- ts: 2026-10-08T21:07:01Z
- lane: nvidia
- task_id: task-f6de93d998a3
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for now_iso in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 39f0a595df851183
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22530
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5b8eb1cd66e1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5b8eb1cd66e1.txt

## Output excerpt

Internal reasoning: Need six tests for now_iso: three happy/path (format, monotonic, plausible year), two error-path (no whitespace/lowercase t, year range), one adversarial (many calls). Use only std and crate items.

```rust
#[cfg(test)]
mod tests_now_iso {
    use super::*;
    use std::time::{SystemTime, UNIX_EPOCH};

    #[test]
    fn returns_correct_format() {
        let s = now_iso();
        assert_eq!(s.len(), 20);
        assert_eq!(s.chars().nth(4), Some('-'));
        assert_eq!(s.chars().nth(7), Some('-'));
        assert_eq!(s.chars().nth(10), Some('T'));
        assert_eq!(s.chars().nth(13), Some(':'));
        assert_eq!(s.chars().nth(16), Some(':'));
        assert_eq!(s.chars().last(), Some('Z'));
    }

    #[test]
    fn monotonic_non_decreasing() {
        let first = now_iso();
        let second = now_iso();
        assert!(second >= first);
    }

    #[test]
    fn plausible_year_range() {
        let s = now_iso();
        let year = s[0..4].parse::<i64>().expect("year parse");
        assert!(year >= 1970 && year <= 2100);
    }

    #[test]
    fn no_whitespace_or_lowercase_t() {
        let s = now_iso();
        assert!(!s.contains(|c: char| c.is_whitespace()));
        assert!(!s.contains('t'));
    }

    #[test]
    fn adversarial_many_calls() {
        for _ in 0..10_000 {
            let _ = now_iso();
        }
    }
}
```
