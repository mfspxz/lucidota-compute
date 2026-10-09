# Burn execution exec-267e3bbacbec

- ts: 2026-10-08T21:01:36Z
- lane: nvidia
- task_id: task-84c6d709c449
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for ct_eq in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4a0bfb5c9bf611ae
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11529
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-267e3bbacbec"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-267e3bbacbec.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_ct_eq {
    use super::ct_eq;

    #[test]
    fn ct_eq_empty_equal() {
        let a = [];
        let b = [];
        assert!(ct_eq(&a, &b));
    }

    #[test]
    fn ct_eq_same_content() {
        let a = b"hello world";
        let b = b"hello world";
        assert!(ct_eq(&a, &b));
    }

    #[test]
    fn ct_eq_single_byte_true_false() {
        let a = [42u8];
        let b_eq = [42u8];
        let b_ne = [43u8];
        assert!(ct_eq(&a, &b_eq));
        assert!(!ct_eq(&a, &b_ne));
    }

    #[test]
    fn ct_eq_different_lengths() {
        let a = [1, 2, 3];
        let b = [1, 2];
        assert!(!ct_eq(&a, &b));
        assert!(!ct_eq(&b, &a));
    }

    #[test]
    fn ct_eq_same_length_one_bit_diff() {
        let a = [0xFF, 0x00, 0xFF];
        let b = [0xFF, 0x01, 0xFF]; // differs in middle byte
        assert!(!ct_eq(&a, &b));
    }

    #[test]
    fn ct_eq_adversarial_hostile_input() {
        // Provide inputs that could cause panic if implementation incorrectly assumes
        // UTF‑8, accesses out‑of‑bounds, or relies on length early‑exit timing.
        let a = vec![0u8; 1024];
        let mut b = a.clone();
        b[512] ^= 0x80; // flip a high bit in the middle
        // ct_eq must return false without panicking.
        assert!(!ct_eq(&a, &b));
        // Also test with zero-length vs huge length to ensure no out‑of‑bounds.
        let empty = [];
        let big = vec![0u8; 65535];
        assert!(!ct_eq(&empty, &big));
        assert!(!ct_eq(&big, &empty));
    }
}
```
