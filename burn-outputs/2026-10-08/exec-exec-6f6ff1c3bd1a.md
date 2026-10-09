# Burn execution exec-6f6ff1c3bd1a

- ts: 2026-10-08T20:11:52Z
- lane: nvidia
- task_id: task-28ab9488bef5
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for ct_eq in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: be50d2330101901e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14480
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6f6ff1c3bd1a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6f6ff1c3bd1a.txt

## Output excerpt

#[cfg(test)]
mod tests_ct_eq {
    use super::ct_eq;

    #[test]
    fn test_ct_eq_empty_slices() {
        let a = [];
        let b = [];
        assert!(ct_eq(&a, &b));
    }

    #[test]
    fn test_ct_eq_single_byte_match() {
        let a = [0x5u8];
        let b = [0x5u8];
        assert!(ct_eq(&a, &b));
    }

    #[test]
    fn test_ct_eq_multi_byte_match() {
        let a = [0x00, 0xff, 0x12, 0x34, 0x56];
        let b = [0x00, 0xff, 0x12, 0x34, 0x56];
        assert!(ct_eq(&a, &b));
    }

    #[test]
    fn test_ct_eq_different_lengths() {
        let a = [1, 2, 3];
        let b = [1, 2];
        assert!(!ct_eq(&a, &b));
    }

    #[test]
    fn test_ct_eq_one_byte_mismatch() {
        let a = [0x10, 0x20, 0x30];
        let b = [0x10, 0x21, 0x30]; // middle byte differs
        assert!(!ct_eq(&a, &b));
    }

    #[test]
    fn test_ct_eq_adversarial_large_input() {
        // Hostile caller provides large buffers with a single-bit difference.
        let mut a = vec![0u8; 1024];
        let mut b = a.clone();
        b[512] ^= 0x01; // flip a bit in the middle
        assert!(!ct_eq(&a, &b));
        // Ensure the function does not panic on empty slices with differing lengths.
        assert!(!ct_eq(&[], &[0u8]));
    }
}
