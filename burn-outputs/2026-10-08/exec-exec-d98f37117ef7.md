# Burn execution exec-d98f37117ef7

- ts: 2026-10-08T20:19:30Z
- lane: nvidia
- task_id: task-01226ceec367
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for floats_rejected in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c229dca988a00cb5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20910
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d98f37117ef7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d98f37117ef7.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::*;
    use serde_json::json;

    #[test]
    fn integer_values_pass() {
        assert!(canonical(&json!(0)).is_ok());
        assert!(canonical(&json!(-1)).is_ok());
        assert!(canonical(&json!(42)).is_ok());
        assert!(canonical(&json!(u64::MAX)).is_ok());
    }

    #[test]
    fn boolean_null_and_string_pass() {
        assert!(canonical(&json!(true)).is_ok());
        assert!(canonical(&json!(false)).is_ok());
        assert!(canonical(&json!(null)).is_ok());
        assert!(canonical(&json!("hello")).is_ok());
        assert!(canonical(&json!("")).is_ok());
    }

    #[test]
    fn containers_without_floats_pass() {
        assert!(canonical(&json!({})).is_ok());
        assert!(canonical(&json!([])).is_ok());
        assert!(canonical(&json!({"a": [], "b": {}})).is_ok());
        assert!(canonical(&json!([null, true, false, ""])).is_ok());
    }

    #[test]
    fn decimal_floats_are_rejected() {
        assert!(canonical(&json!(1.5)).is_err());
        assert!(canonical(&json!(-2.0)).is_err());
        assert!(canonical(&json!(0.0)).is_err());
    }

    #[test]
    fn scientific_notation_floats_are_rejected() {

