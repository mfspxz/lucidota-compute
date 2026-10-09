# Burn execution exec-b70ed77dab04

- ts: 2026-10-08T20:22:41Z
- lane: nvidia
- task_id: task-a1ee5b2115de
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for ct_eq in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5a017b0877cf30f5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 10094
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b70ed77dab04"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b70ed77dab04.txt

## Output excerpt

#[cfg(test)]
mod tests_ct_eq {
    use super::ct_eq;

    #[test]
    fn test_ct_eq_empty_slices() {
        assert!(ct_eq(&[], &[]));
    }

    #[test]
    fn test_ct_eq_equal_nonzero_length() {
        let a = b"hello world";
        let b = b"hello world";
        assert!(ct_eq(a, b));
    }

    #[test]
    fn test_ct_eq_boundary_one_byte_difference() {
        let a = [42u8];
        let b = [43u8];
        assert!(!ct_eq(&a, &b));
    }

    #[test]
    fn test_ct_eq_error_path_length_mismatch() {
        let a = b"short";
        let b = b"significantly longer slice";
        assert!(!ct_eq(a, b));
    }

    #[test]
    fn test_ct_eq_error_path_all_bits_differ() {
        let a = [0u8; 8];
        let b = [255u8; 8];
        assert!(!ct_eq(&a, &b));
    }

    #[test]
    fn test_ct_eq_adversarial_input_no_panic() {
        // Provide same-length slices that cause early divergence in the xor accumulation.
        let a = &[0x00, 0xff, 0x00, 0xff, 0x00];
        let b = &[0xff, 0x00, 0xff, 0x00, 0xff];
        assert!(!ct_eq(a, b));
        // Ensure zero-length slices still work (edge case).
        assert!(ct_eq(&[], &[]));
    }
}
