# Burn execution exec-91cc253ddb79

- ts: 2026-10-08T20:52:37Z
- lane: nvidia
- task_id: task-1590864ea236
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for lower in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5a3d09567f723a66
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27512
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-91cc253ddb79"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-91cc253ddb79.txt

## Output excerpt

#[cfg(test)]
mod tests_lower {
    use super::DimState;
    use std::panic;

    #[test]
    fn test_unknown_lower() {
        assert_eq!(DimState::Unknown.lower(), "unknown");
    }

    #[test]
    fn test_asserted_lower() {
        assert_eq!(DimState::Asserted.lower(), "asserted");
    }

    #[test]
    fn test_verified_lower() {
        assert_eq!(DimState::Verified.lower(), "verified");
    }

    #[test]
    fn test_failed_lower() {
        assert_eq!(DimState::Failed.lower(), "failed");
    }

    #[test]
    fn test_lower_returns_static_str() {
        // Verify that the returned &str points to the expected literal's address.
        let ptr = DimState::Unknown.lower() as *const str;
        let expected_ptr = "unknown" as *const str;
        assert_eq!(ptr, expected_ptr);
    }

    #[test]
    fn test_lower_adversarial_invalid_discriminant() {
        // Create an invalid DimState value via transmute (out‑of‑range discriminant).
        let invalid: DimState = unsafe { std::mem::transmute::<u8, DimState>(5) };
        // Invoking lower on an invalid discriminant is UB; catch any panic to avoid test harness crash.
        let outcome = panic::catch_unwind(|| invalid.lower());
        assert!(outcome.is_err(), "calling lower on invalid DimState should panic");
    }
}
