# Burn execution exec-51da28acc66b

- ts: 2026-10-08T21:11:34Z
- lane: nvidia
- task_id: task-3e0068275cc1
- kind: testgen_rs (round 16)
- objective: generate 6 unit tests for ct_eq in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0b9c03c259f5cb62
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17398
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-51da28acc66b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-51da28acc66b.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_ct_eq {
    use super::ct_eq;

    #[test]
    fn ct_eq_equal_empty() {
        assert!(ct_eq(&[], &[]));
    }

    #[test]
    fn ct_eq_equal_single() {
        assert!(ct_eq(&[0x5a], &[0x5a]));
    }

    #[test]
    fn ct_eq_equal_multi() {
        let a = [1u8, 2, 3, 255];
        let b = [1u8, 2, 3, 255];
        assert!(ct_eq(&a, &b));
    }

    #[test]
    fn ct_eq_diff_length() {
        assert!(!ct_eq(&[1u8, 2], &[1]));
    }

    #[test]
    fn ct_eq_diff_first_byte() {
        assert!(!ct_eq(&[0u8, 1, 2], &[255, 1, 2]));
    }

    #[test]
    fn ct_eq_adversarial_overlapping_slices() {
        let mut v = vec![0u8; 10];
        v[4] = 0;
        v[5] = 42;
        let a = &v[0..6]; // [0,0,0,0,0,42,0,0,0,0] -> first 6
        let b = &v[4..10]; // [0,42,0,0,0,0]
        assert!(!ct_eq(a, b));
    }
}
```
