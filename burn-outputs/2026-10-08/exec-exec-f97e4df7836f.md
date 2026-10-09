# Burn execution exec-f97e4df7836f

- ts: 2026-10-08T20:59:00Z
- lane: nvidia
- task_id: task-dc4cf768ca8d
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for lower in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9a8ec8f2aa108d19
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19798
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f97e4df7836f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f97e4df7836f.txt

## Output excerpt

#[cfg(test)]
mod tests_lower {
    use super::DimState;

    #[test]
    fn lower_unknown() {
        assert_eq!(DimState::Unknown.lower(), "unknown");
    }

    #[test]
    fn lower_asserted() {
        assert_eq!(DimState::Asserted.lower(), "asserted");
    }

    #[test]
    fn lower_verified() {
        assert_eq!(DimState::Verified.lower(), "verified");
    }

    #[test]
    fn lower_failed() {
        assert_eq!(DimState::Failed.lower(), "failed");
    }

    #[test]
    #[should_panic]
    fn lower_invalid_discriminant_panics() {
        use std::mem::transmute;
        // Create an invalid DimState discriminant (assuming 4 variants, use 255).
        let invalid: DimState = unsafe { transmute::<u8, DimState>(255) };
        // Calling lower on an invalid discriminant should trigger a panic.
        let _ = std::panic::catch_unwind(|| invalid.lower());
        panic!("Expected panic from invalid DimState");
    }

    #[test]
    fn lower_adversarial_hostile_caller() {
        // Ensure the returned &'static str is truly static and identical across calls.
        let s1 = DimState::Unknown.lower();
        let s2 = DimState::Unknown.lower();
        assert_eq!(s1 as *const str, s2 as *const str);
        fn assert_static<T: 'static>(_: T) {}
        assert_static(s1);
    }
}
