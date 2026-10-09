# Burn execution exec-b3e6aff15e54

- ts: 2026-10-08T20:49:32Z
- lane: nvidia
- task_id: task-31ff4890abab
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for epoch_zero in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: de8ec9c90635ae16
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 10736
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b3e6aff15e54"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b3e6aff15e54.txt

## Output excerpt

#[cfg(test)]
mod tests_epoch_zero {
    use super::{iso8601, parse_iso8601};

    #[test]
    fn epoch_zero_happy() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn iso8601_one_second() {
        assert_eq!(iso8601(1), "1970-01-01T00:00:01Z");
    }

    #[test]
    fn iso8601_negative_one_second() {
        assert_eq!(iso8601(-1), "1969-12-31T23:59:59Z");
    }

    #[test]
    fn parse_rejects_missing_z() {
        assert!(parse_iso8601("2026-10-08T17:00:00").is_err());
    }

    #[test]
    fn parse_rejects_invalid_month() {
        assert!(parse_iso8601("2026-13-01T00:00:00Z").is_err());
    }

    #[test]
    fn parse_adversarial_long_input() {
        let long = "a".repeat(10_000) + "Z";
        assert!(parse_iso8601(&long).is_err());
    }
}
