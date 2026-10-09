# Burn execution exec-96a2e48a4067

- ts: 2026-10-08T20:40:56Z
- lane: nvidia
- task_id: task-7a0be1e4fe78
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1a2c2daf1e568fc5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24987
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-96a2e48a4067"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-96a2e48a4067.txt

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
    fn known_date() {
        assert_eq!(iso8601(1791478800), "2026-10-08T17:00:00Z");
    }

    #[test]
    fn max_u64_boundary() {
        let secs = u64::MAX;
        let result = iso8601(secs);
        assert!(result.len() == 20 && result.ends_with('Z'));
        let parts: Vec<&str> = result.split(&['-', 'T', ':'][..]).collect();
        assert_eq!(parts.len(), 4);
        let y = parts[0].parse::<i32>().ok().expect("year parse");
        let m = parts[1].parse::<u32>().ok().expect("month parse");
        let d = parts[2].parse::<u32>().ok().expect("day parse");
        assert!(m >= 1 && m <= 12);
        assert!(d >= 1 && d <= 31);
    }

    #[test]
    fn error_path_invalid_month() {
        let secs = 1234567890u64;
        let s = iso8601(secs);
        let parts: Vec<&str> = s.split(&['-', 'T', ':'][..]).collect();
        let m = parts[1].parse::<u32>().unwrap();
        assert!(m >= 1 && m <= 12, "month out of range: {}", m);
    }

    #[test]
    fn error_path_invalid_day() {
        let secs = 9876543210u64;
        let s = iso8601(secs);
        let parts: Vec<&str> = s.split(&['-', 'T', ':'][..]).collect();
        let d = parts[2].parse::<u32>().unwrap();
        assert!(d >= 1 && d <= 31, "day out of range: {}", d);
    }

    #[test]
    fn adversarial_hostile_caller() {
        let overflow_secs = (i64::MAX as u64) * 86400 + 1;
        let result = panic::catch_unwind(|| iso8601(overflow_secs));
        assert!(result.is_ok(), "iso8601 panicked on hostile input");
        let s = result.unwrap();
        assert_eq!(s.len(), 20);
        assert!(s.ends_with('Z'));
    }
}
