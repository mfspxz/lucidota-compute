# Burn execution exec-587c85cb1095

- ts: 2026-10-08T20:35:51Z
- lane: nvidia
- task_id: task-aef84a83afa0
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for ct_eq in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5f85886fd1b7bdf0
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 26072
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-587c85cb1095"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-587c85cb1095.txt

## Output excerpt

#[cfg(test)]
mod tests_ct_eq {
    use super::ct_eq;

    #[test]
    fn test_eq_empty() {
        let a = [];
        let b = [];
        assert!(ct_eq(&a, &b));
    }

    #[test]
    fn test_eq_single_byte() {
        let a = [0xFF];
        let b = [0xFF];
        assert!(ct_eq(&a, &b));
    }

    #[test]
    fn test_eq_multiple_bytes() {
        let a = [0x00, 0xAB, 0xCD, 0xEF];
        let b = [0x00, 0xAB, 0xCD, 0xEF];
        assert!(ct_eq(&a, &b));
    }

    #[test]
    fn test_ne_length_mismatch() {
        let a = [1, 2, 3];
        let b = [1, 2];
        assert!(!ct_eq(&a, &b));
    }

    #[test]
    fn test_ne_first_byte_diff() {
        let a = [0x00, 0x01, 0x02];
        let b = [0xFF, 0x01, 0x02];
        assert!(!ct_eq(&a, &b));
    }

    #[test]
    fn test_adversarial_null_ptr_zero_len() {
        // Hostile caller could fabricate a zero‑length slice from a null pointer.
        // The function must treat it as an empty slice and not crash.
        let ptr: *const u8 = std::ptr::null();
        let a = unsafe { std::slice::from_raw_parts(ptr, 0) };
        let b = &[];
        assert!(ct_eq(a, b));
    }
}
