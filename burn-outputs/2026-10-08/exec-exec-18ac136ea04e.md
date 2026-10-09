# Burn execution exec-18ac136ea04e

- ts: 2026-10-08T20:29:10Z
- lane: nvidia
- task_id: task-0b2e3c22fb56
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for ct_eq in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a17f3faae0485fde
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12479
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-18ac136ea04e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-18ac136ea04e.txt

## Output excerpt

#[cfg(test)]
mod tests_ct_eq {
    use super::ct_eq;

    #[test]
    fn test_eq_empty() {
        assert!(ct_eq(&[], &[]));
    }

    #[test]
    fn test_eq_single_byte_equal() {
        assert!(ct_eq(&[42], &[42]));
    }

    #[test]
    fn test_eq_single_byte_different() {
        assert!(!ct_eq(&[0], &[255]));
    }

    #[test]
    fn test_eq_different_lengths() {
        assert!(!ct_eq(&[1, 2, 3], &[1, 2]));
    }

    #[test]
    fn test_eq_long_equal() {
        let a = vec![0u8; 1024];
        let b = a.clone();
        assert!(ct_eq(&a, &b));
    }

    #[test]
    fn test_adversarial_hostile_caller() {
        // Different lengths but same prefix
        let a = b"hello\0world";
        let b = b"hello";
        assert!(!ct_eq(&a[..5], &b));
        // Same length, all bytes differ
        let c = [0u8; 64];
        let d = [255u8; 64];
        assert!(!ct_eq(&c, &d));
        // Ensure function does not panic on any input
        let e = &[1u8, 2, 3];
        let f = &[1u8, 2, 4];
        let _ = ct_eq(e, f);
    }
}
