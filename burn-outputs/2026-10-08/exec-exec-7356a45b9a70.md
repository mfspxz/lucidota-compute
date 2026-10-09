# Burn execution exec-7356a45b9a70

- ts: 2026-10-08T20:32:34Z
- lane: nvidia
- task_id: task-8075a1086f95
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for ct_eq in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: aaeb6d9bec407651
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23096
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-7356a45b9a70"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7356a45b9a70.txt

## Output excerpt

#[cfg(test)]
mod tests_ct_eq {
    use super::ct_eq;

    #[test]
    fn ct_eq_identical_empty() {
        let a = [];
        let b = [];
        assert!(ct_eq(&a, &b));
    }

    #[test]
    fn ct_eq_identical_nonempty() {
        let a = [0x01, 0x23, 0x45, 0x67, 0x89, 0xab, 0xcd, 0xef];
        let b = a;
        assert!(ct_eq(&a, &b));
    }

    #[test]
    fn ct_eq_length_mismatch() {
        let a = [0x00; 5];
        let b = [0x00; 6];
        assert!(!ct_eq(&a, &b));
    }

    #[test]
    fn ct_eq_one_byte_diff() {
        let a = [0x10, 0x20, 0x30];
        let b = [0x10, 0x20, 0x31];
        assert!(!ct_eq(&a, &b));
    }

    #[test]
    fn ct_eq_all_bytes_diff() {
        let a = [0x00; 32];
        let b = [0xff; 32];
        assert!(!ct_eq(&a, &b));
    }

    #[test]
    fn ct_eq_adversarial_hostile_caller() {
        // Hostile caller attempts to probe via overlapping slices.
        let mut buf = [0x42u8; 64];
        // Make halves differ.
        for i in 32..64 {
            buf[i] ^= 0x01;
        }
        let a = &buf[0..32];
        let b = &buf[32..64];
        assert!(!ct_eq(a, b));
        // Zero-length vs non-zero must not panic.
        assert!(!ct_eq(&[], &[0x01]));
    }
}
