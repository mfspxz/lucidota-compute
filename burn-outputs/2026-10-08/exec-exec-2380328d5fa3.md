# Burn execution exec-2380328d5fa3

- ts: 2026-10-08T20:20:11Z
- lane: nvidia
- task_id: task-70faabc87bf9
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for as_str in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 757b55a03b02b9ad
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23162
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2380328d5fa3"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2380328d5fa3.txt

## Output excerpt

#[cfg(test)]
mod tests_as_str {
    use super::*;
    use std::panic;

    #[test]
    fn test_as_str_unknown() {
        assert_eq!(DimState::Unknown.as_str(), "UNKNOWN");
    }

    #[test]
    fn test_as_str_asserted() {
        assert_eq!(DimState::Asserted.as_str(), "ASSERTED");
    }

    #[test]
    fn test_as_str_verified() {
        assert_eq!(DimState::Verified.as_str(), "VERIFIED");
    }

    #[test]
    fn test_as_str_not_lowercase_asserted() {
        assert_ne!(DimState::Asserted.as_str(), "asserted");
    }

    #[test]
    fn test_as_str_not_lowercase_failed() {
        assert_ne!(DimState::Failed.as_str(), "failed");
    }

    #[test]
    fn test_as_str_adversarial_invalid_memory() {
        let ptr: *const DimState = 0xdeadbeef as *const _;
        let result = panic::catch_unwind(|| unsafe { &*ptr }.as_str());
        assert!(result.is_err());
    }
}
