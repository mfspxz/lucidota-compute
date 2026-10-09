# Burn execution exec-99e7033bc917

- ts: 2026-10-08T20:26:53Z
- lane: nvidia
- task_id: task-b303d54923d0
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for ct_eq in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0a5fc4c53b112ca2
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 68760
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-99e7033bc917"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-99e7033bc917.txt

## Output excerpt

Internal reasoning: We need six #[test] functions for ct_eq: three happy/path/boundary (empty equal, single-byte equal, multi-byte equal), two error-path (length mismatch, first byte differ), and one adversarial test that feeds hostile input (e.g., from an environment variable) to ensure the function does not panic. All tests use only std and crate items, import ct_eq via super::ct_eq, and reside in a #[cfg(test)] mod tests_ct_eq block.

[BEGIN DELIVERABLE]
#[cfg(test)]
mod tests_ct_eq {
    use super::ct_eq;

    #[test]
    fn ct_eq_empty_equal() {
        assert!(ct_eq(&[], &[]));
    }

    #[test]
    fn ct_eq_single_equal() {
        let a = [42u8];
        let b = [42u8];
        assert!(ct_eq(&a, &b));
    }

    #[test]
    fn ct_eq_many_equal() {
        let a = [0, 1, 2, 3, 255];
        let b = a;
        assert!(ct_eq(&a, &b));
    }

    #[test]
    fn ct_eq_length_mismatch() {
        let a = [1, 2];
        let b = [1];
        assert!(!ct_eq(&a, &b));
    }

    #[test]
    fn ct_eq_first_byte_diff() {
        let a = [0, 255];
        let b = [1, 255];
        assert!(!ct_eq(&a, &b));
    }

    #[test]
    fn ct_eq_adversarial_hostile_caller() {
        // Hostile input: arbitrary bytes from environment variable.
        if let Ok(val) = std::env::var_os("CT_EQ_TEST_INPUT") {
            let bytes = &val.into_string().unwrap_or_default().into_bytes();
            let mid = bytes.len() / 2;
            let (left, right) = bytes.split_at(mid);
            // Ensure the function does not panic on any slice input.
            let _ = ct_eq(left, right);
        } else {
            // Deterministic fallback.
            let a = b"\xFF\xFE\xFD";
            let b = b"\xFF\xFE\xFC";
            assert!(!ct_eq(&a, &b));
        }
    }
}
[END DELIVERABLE]
