# Burn execution exec-b13b089cf068

- ts: 2026-10-08T20:34:23Z
- lane: nvidia
- task_id: task-f5fd8199ffde
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 76053509a54186f0
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19989
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b13b089cf068"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b13b089cf068.txt

## Output excerpt

#[cfg(test)]
mod tests_iso8601 {
    use super::*;

    #[test]
    fn epoch_zero() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn known_date() {
        assert_eq!(iso8601(1791478800), "2026-10-08T17:00:00Z");
    }

    #[test]
    fn leap_year_date() {
        // 2020-02-29 12:34:56 UTC
        let secs = 1582995296;
        assert_eq!(iso8601(secs), "2020-02-29T12:34:56Z");
    }

    #[test]
    fn month_day_invariants() {
        for &secs in &[0u64, 86400, 31536000, 1234567890, u64::MAX] {
            let s = iso8601(secs);
            let parts: Vec<&str> = s.split('-').collect();
            assert_eq!(parts.len(), 3);
            let month: u32 = parts[1].parse().expect("month parse");
            let day_part = &parts[2][..2];
            let day: u32 = day_part.parse().expect("day parse");
            assert!(1..=12.contains(&month));
            assert!(1..=31.contains(&day));
        }
    }

    #[test]
    fn year_bounds() {
        for &secs in &[0u64, 86400 * 365 * 10000, u64::MAX] {
            let s = iso8601(secs);
            let year_str = &s[..4];
            let year: i64 = year_str.parse().expect("year parse");
            assert!(year >= 0);
        }
    }

    #[test]
    fn adversarial_large_input() {
        let s = iso8601(u64::MAX);
        assert_eq!(s.len(), 20);
        assert!(s.ends_with('Z'));
        let sec_part = &s[17..19];
        assert!(sec_part.chars().all(|c| c.is_ascii_digit()));
    }
}
