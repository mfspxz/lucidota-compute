# Burn execution exec-18cb1888bcf2

- ts: 2026-10-08T20:29:05Z
- lane: nvidia
- task_id: task-929553c7ce33
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for floats_rejected in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 792e42004e74791f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15821
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-18cb1888bcf2"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-18cb1888bcf2.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::canonical;

    #[test]
    fn rejects_simple_float() {
        assert!(canonical(&json!({"x": 1.5})).is_err());
    }

    #[test]
    fn rejects_zero_float() {
        assert!(canonical(&json!({"x": 0.0})).is_err());
    }

    #[test]
    fn rejects_negative_float() {
        assert!(canonical(&json!({"x": -2.718})).is_err());
    }

    #[test]
    fn accepts_integer() {
        assert!(canonical(&json!({"x": 42})).is_ok());
    }

    #[test]
    fn accepts_string() {
        assert!(canonical(&json!({"x": "hello"})).is_ok());
    }

    #[test]
    fn adversarial_nested_float() {
        assert!(canonical(&json!({"data": [1, 2.0, 3]})).is_err());
    }
}
