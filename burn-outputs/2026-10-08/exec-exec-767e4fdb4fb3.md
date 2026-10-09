# Burn execution exec-767e4fdb4fb3

- ts: 2026-10-08T21:05:42Z
- lane: nvidia
- task_id: task-dc893a1ac1cc
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for as_str in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c35c22f3d95c9d78
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 28546
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-767e4fdb4fb3"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-767e4fdb4fb3.txt

## Output excerpt

#[cfg(test)]
mod tests_as_str {
    use super::DimState;
    use std::mem::transmute;

    // ----- happy‑path / boundary -----
    #[test]
    fn test_all_variants_return_expected_strings() {
        let cases = [
            (DimState::Unknown, "UNKNOWN"),
            (DimState::Asserted, "ASSERTED"),
            (DimState::Verified, "VERIFIED"),
            (DimState::Failed, "FAILED"),
        ];
        for (state, expected) in &cases {
            assert_eq!(state.as_str(), *expected);
        }
    }

    #[test]
    fn test_as_str_is_uppercase_counterpart_of_lower() {
        let states = [
            DimState::Unknown,
            DimState::Asserted,
            DimState::Verified,
            DimState::Failed,
        ];
        for s in &states {
            assert_eq!(s.as_str().to_ascii_lowercase(), s.lower());
        }
    }

    #[test]
    fn test_as_str_returns_exact_static_literal() {
        // The function must return the literal itself, not a copy.
        assert!(std::ptr::eq(DimState::Unknown.as_str(), "UNKNOWN"));
        assert!(std::ptr::eq(DimState::Asserted.as_str(), "ASSERTED"));
        assert!(std::ptr::eq(DimState::Verified.as_str(), "VERIFIED"));
        assert!(std::ptr::eq(DimState::Failed.as_str(), "FAILED"));
    }

    // ----- error‑path -----
    #[test]
    fn test_as_str_never_returns_empty() {
        let states = [
            DimState::Unknown,
            DimState::Asserted,
            DimState::Verified,
            DimState::Failed,
        ];
        for s in &states {
            assert!(!s.as_str().is_empty());
        }
    }

    #[test]
    fn test_as_str_not_equal_to_lowercase() {
        let states = [
            DimState::Unknown,
            DimState::Asserted,
            DimState::Verified,
            DimState::Failed,
        ];
        for s in &states {
            assert_ne!(s.as_str(), s.lower());
        }
    }

    // ----- adversarial (malformed input / hostile caller) -----
    #[test]
    fn test_as_str_adversarial_invalid_enum() {
        // Create a DimState with an invalid discriminant via transmute.
        let invalid: DimState = unsafe { transmute::<u8, DimState>(255) };
        // If the call panics, catch_unwind captures it; otherwise we check the result.
        let result = std::panic::catch_unwind(|| invalid.as_str());
        match result {
            Ok(s) => {
                // The returned string must not be one of the valid literals.
                assert!(
                    !["UNKNOWN", "ASSERTED", "VERIFIED", "FAILED"].contains(&s),
                    "invalid DimState returned a valid string: {}",
                    s
                );
            }
            Err(_) => {
                // Panicking is also acceptable.
            }
        }
    }
}
