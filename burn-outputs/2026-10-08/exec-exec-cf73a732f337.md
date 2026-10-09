# Burn execution exec-cf73a732f337

- ts: 2026-10-08T20:36:18Z
- lane: nvidia
- task_id: task-af147eb46e25
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for lower in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5e305ecc67aadacb
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19745
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-cf73a732f337"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-cf73a732f337.txt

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
    fn lower_returns_static_str() {
        fn assert_static<T: 'static>(_: T) {}
        assert_static(DimState::Unknown.lower());
    }

    #[test]
    fn lower_does_not_return_wrong_values() {
        assert_ne!(DimState::Unknown.lower(), "asserted");
        assert_ne!(DimState::Asserted.lower(), "unknown");
        assert_ne!(DimState::Verified.lower(), "failed");
        assert_ne!(DimState::Failed.lower(), "verified");
    }

    #[test]
    fn lower_adversarial_transmuted() {
        use std::mem::transmute;
        for &bits in &[0u8, 1, 2, 3, 255] {
            let state: DimState = unsafe { transmute(bits) };
            let s = state.lower();
            assert!(
                s == "unknown" ||
                s == "asserted" ||
                s == "verified" ||
                s == "failed",
                "unexpected lower() output for bits {bits}: {s:?}"
            );
        }
    }
}
