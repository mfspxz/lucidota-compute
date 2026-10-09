# Burn execution exec-effa4fb107c3

- ts: 2026-10-08T21:08:20Z
- lane: nvidia
- task_id: task-c2075003f514
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for ct_eq in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: bd12f948e8f30d9f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22570
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-effa4fb107c3"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-effa4fb107c3.txt

## Output excerpt

#[cfg(test)]
mod tests_ct_eq {
    use super::ct_eq;

    #[test]
    fn test_ct_eq_empty_equal() {
        let a = [];
        let b = [];
        assert!(ct_eq(&a, &b));
    }

    #[test]
    fn test_ct_eq_single_byte_equal() {
        let a = [0x5u8];
        let b = [0x5u8];
        assert!(ct_eq(&a, &b));
    }

    #[test]
    fn test_ct_eq_length_mismatch_false() {
        let a = [1, 2, 3];
        let b = [1, 2];
        assert!(!ct_eq(&a, &b));
    }

    #[test]
    fn test_ct_eq_one_byte_diff() {
        let a = [0x00];
        let b = [0x01];
        assert!(!ct_eq(&a, &b));
    }

    #[test]
    fn test_ct_eq_multi_byte_diff() {
        let a = [0xFF, 0x00, 0xAA];
        let b = [0xFF, 0x01, 0xAA];
        assert!(!ct_eq(&a, &b));
    }

    #[test]
    fn test_ct_eq_adversarial_overlapping_slices() {
        let data = [0x10u8, 0x20, 0x30, 0x40];
        let a = &data[0..3];
        let b = &data[1..4];
        assert!(!ct_eq(a, b));
        let c = &data[0..2];
        let d = &data[0..2];
        assert!(ct_eq(c, d));
    }
}
