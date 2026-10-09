# Burn execution exec-95360b1cccbc

- ts: 2026-10-08T20:26:59Z
- lane: nvidia
- task_id: task-0bec4b13249f
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for epoch_zero in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9f29c9a19d1e0bea
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15110
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-95360b1cccbc"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-95360b1cccbc.txt

## Output excerpt

Internal reasoning: outline test plan, count tokens <300.

Now final answer: only the test module.



#[cfg(test)]
mod tests_epoch_zero {
    use super::{iso8601, parse_iso8601};

    #[test]
    fn epoch_zero_happy() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn epoch_one_second_after() {
        assert_eq!(iso8601(1), "1970-01-01T00:00:01Z");
    }

    #[test]
    fn epoch_one_second_before() {
        assert_eq!(iso8601(-1), "1969-12-31T23:59:59Z");
    }

    #[test]
    fn parse_rejects_missing_z() {
        assert!(parse_iso8601("1970-01-01T00:00:00").is_err());
    }

    #[test]
    fn parse_rejects_invalid_month() {
        assert!(parse_iso8601("2026-13-08T17:00:00Z").is_err());
    }

    #[test]
    fn parse_adversarial_embedded_null() {
        assert!(parse_iso8601("1970-01-01T00:00:00Z\0").is_err());
    }
}
