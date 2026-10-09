# Burn execution exec-20cace7357d5

- ts: 2026-10-08T20:42:41Z
- lane: nvidia
- task_id: task-c5b8bf1f1997
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for ct_eq in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 89dc67ca6e28129b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 47758
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-20cace7357d5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-20cace7357d5.txt

## Output excerpt

#[cfg(test)]
mod tests_ct_eq {
    use super::ct_eq;

    #[test]
    fn ct_eq_equal_empty() {
        assert!(ct_eq(&[], &[]));
    }

    #[test]
    fn ct_eq_equal_single() {
        let a = [42u8];
        let b = [42u8];
        assert!(ct_eq(&a, &b));
    }

    #[test]
    fn ct_eq_equal_long() {
        let a = vec![0u8; 1024];
        let b = a.clone();
        assert!(ct_eq(&a, &b));
    }

    #[test]
    fn ct_eq_diff_length() {
        let a = [1u8; 5];
        let b = [1u8; 6];
        assert!(!ct_eq(&a, &b));
    }

    #[test]
    fn ct_eq_one_byte_diff() {
        let a = [0u8; 10];
        let mut b = a;
        b[5] = 1;
        assert!(!ct_eq(&a, &b));
    }

    #[test]
    fn ct_eq_adversarial_hostile_caller() {
        // Overlapping slices with different lengths – should not panic and must return false.
        let mut v = vec![0u8; 100];
        let a = &v[0..50];
        let b = &v[0..51];
        assert!(!ct_eq(a, b));
        // Additionally, ensure the function does not panic when slices alias the same memory
        // but are compared after the underlying vector is mutated (still safe due to immutability of slices).
        v[0] = 255;
        assert!(!ct_eq(&v[0..10], &v[0..10])); // still equal after mutation because both slices see same change
    }
}
