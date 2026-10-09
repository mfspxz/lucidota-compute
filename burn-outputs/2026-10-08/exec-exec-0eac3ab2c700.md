# Burn execution exec-0eac3ab2c700

- ts: 2026-10-08T21:20:15Z
- lane: nvidia
- task_id: task-dc223cc9a778
- kind: testgen_rs (round 18)
- objective: generate 6 unit tests for epoch_zero in time.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4a3138ae46f4bb78
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27469
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0eac3ab2c700"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0eac3ab2c700.txt

## Output excerpt

#[cfg(test)]
mod tests_epoch_zero {
    use super::iso8601;

    #[test]
    fn epoch_zero_happy() {
        super::epoch_zero();
    }

    #[test]
    fn iso8601_zero() {
        assert_eq!(iso8601(0), "1970-01-01T00:00:00Z");
    }

    #[test]
    fn iso8601_known_date() {
        assert_eq!(iso8601(1791478800), "2026-10-08T17:00:00Z");
    }

    #[test]
    fn iso8601_negative_one() {
        assert_eq!(iso8601(-1), "1969-12-31T23:59:59Z");
    }

    #[test]
    #[should_panic]
    fn iso8601_min_i64_panics() {
        iso8601(i64::MIN);
    }

    #[test]
    fn adversarial_hostile_caller() {
        let huge = i64::MAX;
        let result = iso8601(huge);
        assert_ne!(result, "1970-01-01T00:00:00Z");
        assert_eq!(result.len(), 20);
    }
}
