# Burn execution exec-cf5a3418fa27

- ts: 2026-10-08T20:45:27Z
- lane: nvidia
- task_id: task-7a82df3b5557
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for ct_eq in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ff438d011775f3ab
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20173
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-cf5a3418fa27"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-cf5a3418fa27.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_ct_eq {
    use super::ct_eq;

    #[test]
    fn test_equal_empty() {
        // CI check: ct_eq([], []) must be true
        assert!(ct_eq(&[], &[]));
    }

    #[test]
    fn test_equal_nonempty() {
        // CI check: ct_eq([1,2,3], [1,2,3]) must be true
        let a = [1u8, 2, 3];
        let b = [1u8, 2, 3];
        assert!(ct_eq(&a, &b));
    }

    #[test]
    fn test_different_length_false() {
        // CI check: ct_eq([0], [0,0]) must be false
        assert!(!ct_eq(&[0u8], &[0u8, 0]));
    }

    #[test]
    fn test_same_length_one_byte_diff() {
        // CI check: ct_eq([0xFF], [0xFE]) must be false
        assert!(!ct_eq(&[0xFFu8], &[0xFEu8]));
    }

    #[test]
    fn test_same_length_multiple_bytes_diff() {
        // CI check: ct_eq([0x00,0xFF], [0xFF,0x00]) must be false
        assert!(!ct_eq(&[0x00u8, 0xFF], &[0xFFu8, 0x00]));
    }

    #[test]
    fn test_adversarial_hostile_input() {
        // CI check: ct_eq must not panic on large, attacker‑controlled slices
        let a = vec![0u8; 1024];
        let b = vec![255u8; 1024];
        assert!(!ct_eq(&a, &b));
    }
}
```
