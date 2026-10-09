# Burn execution exec-54c17e000cbf

- ts: 2026-10-08T20:51:49Z
- lane: nvidia
- task_id: task-6ebafd67dd11
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for ct_eq in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a083d2149a174551
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13934
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-54c17e000cbf"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-54c17e000cbf.txt

## Output excerpt

#[cfg(test)]
mod tests_ct_eq {
    use super::ct_eq;

    #[test]
    fn test_ct_eq_empty() {
        let a = [];
        let b = [];
        assert!(ct_eq(&a, &b));
    }

    #[test]
    fn test_ct_eq_identical() {
        let a = [1, 2, 3, 255];
        let b = [1, 2, 3, 255];
        assert!(ct_eq(&a, &b));
    }

    #[test]
    fn test_ct_eq_one_byte_diff() {
        let a = [0, 0, 0];
        let b = [0, 1, 0];
        assert!(!ct_eq(&a, &b));
    }

    #[test]
    fn test_ct_eq_different_lengths() {
        let a = [1, 2];
        let b = [1];
        assert!(!ct_eq(&a, &b));
    }

    #[test]
    fn test_ct_eq_all_bytes_differ() {
        let a = [0; 10];
        let b = [255; 10];
        assert!(!ct_eq(&a, &b));
    }

    #[test]
    fn test_ct_eq_adversarial_length_check() {
        // a is a prefix of b but longer; length mismatch must cause false
        let a = [0u8; 100];
        let b = [0u8; 101];
        assert!(!ct_eq(&a, &b));
        // reverse case
        let c = [0u8; 101];
        let d = [0u8; 100];
        assert!(!ct_eq(&c, &d));
    }
}
