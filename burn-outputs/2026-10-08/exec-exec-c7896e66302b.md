# Burn execution exec-c7896e66302b

- ts: 2026-10-08T20:58:28Z
- lane: nvidia
- task_id: task-ded0317b4539
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for ct_eq in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ecfe8d14948c3c9f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21169
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c7896e66302b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c7896e66302b.txt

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
    fn test_eq_same_content() {
        let a = [10, 20, 30];
        let b = [10, 20, 30];
        assert!(ct_eq(&a, &b));
    }

    #[test]
    fn test_eq_all_zero() {
        let a = [0; 5];
        let b = [0; 5];
        assert!(ct_eq(&a, &b));
    }

    #[test]
    fn test_eq_length_mismatch() {
        let a = [1, 2];
        let b = [1];
        assert!(!ct_eq(&a, &b));
    }

    #[test]
    fn test_eq_one_byte_diff() {
        let a = [5, 5, 5];
        let b = [5, 5, 6];
        assert!(!ct_eq(&a, &b));
    }

    #[test]
    fn test_eq_adversarial_nonutf8_and_large() {
        let a = vec![0xFFu8; 1_000_000];
        let b = a.clone();
        assert!(ct_eq(&a, &b));

        let mut b = a.clone();
        b[500_000] = 0x00;
        assert!(!ct_eq(&a, &b));

        let a = &[0xC0, 0x80];
        let b = &[0xC0, 0x81];
        assert!(!ct_eq(a, b));
    }
}
