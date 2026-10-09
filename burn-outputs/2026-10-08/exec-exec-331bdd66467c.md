# Burn execution exec-331bdd66467c

- ts: 2026-10-08T20:23:20Z
- lane: nvidia
- task_id: task-47eab35216f8
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for lower in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 762e993bb42799fd
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16992
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-331bdd66467c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-331bdd66467c.txt

## Output excerpt

```rust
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
    fn lower_idempotent() {
        let first = DimState::Verified.lower();
        let second = DimState::Verified.lower();
        assert_eq!(first, second);
    }

    #[test]
    fn lower_adversarial_invalid_enum() {
        use std::mem::transmute;
        // Create a DimState with an invalid discriminant (4) – only 0..3 are valid.
        let invalid: DimState = unsafe { transmute::<u8, DimState>(4) };
        // Calling `lower` on an invalid enum should trigger panic due to UB; we catch it.
        let outcome = std::panic::catch_unwind(|| invalid.lower());
        assert!(outcome.is_err(), "expected a panic when lower is called on invalid DimState");
    }
}
```
