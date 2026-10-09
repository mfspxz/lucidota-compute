# Burn execution exec-1b189fd29d54

- ts: 2026-10-08T20:36:42Z
- lane: nvidia
- task_id: task-e12660b3ff1a
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for iso8601 in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 210f4c5d591f7591
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21417
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1b189fd29d54"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1b189fd29d54.txt

## Output excerpt

#[cfg(test)]
mod tests_iso8601 {
    use super::*;

    #[test]
    fn epoch_zero() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn known_future_date() {
        // 2026-10-08T17:00:00Z
        assert_eq!(iso8601(1791478800), "2026-10-08T17:00:00Z");
    }

    #[test]
    fn leap_day() {
        // 2020-02-29T00:00:00Z
        assert_eq!(iso8601(1582934400), "2020-02-29T00:00:00Z");
    }

    #[test]
    fn parse_rejects_bad_shape() {
        let err = parse_iso8601("2023-01-01T00:00:00").unwrap_err();
        assert!(err.contains("bad timestamp shape"));
    }

    #[test]
    fn parse_rejects_out_of_range() {
        // month 0
        let err = parse_iso8601("2023-00-01T00:00:00Z").unwrap_err();
        assert!(err.contains("timestamp out of range"));
        // hour 24
        let err = parse_iso8601("2023-01-01T24:00:00Z").unwrap_err();
        assert!(err.contains("timestamp out of range"));
        // second 61
        let err = parse_iso8601("2023-01-01T00:00:61Z").unwrap_err();
        assert!(err.contains("timestamp out of range"));
    }

   
