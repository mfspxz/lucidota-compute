# Burn execution exec-f7f5cc5aeb26

- ts: 2026-10-08T20:58:19Z
- lane: nvidia
- task_id: task-bf86008f7e7c
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for hmac_sha256 in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0f6373bb74dfec73
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12521
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f7f5cc5aeb26"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f7f5cc5aeb26.txt

## Output excerpt

#[cfg(test)]
mod tests_hmac_sha256 {
    use super::{hmac_sha256, ct_eq};

    #[test]
    fn hmac_sha256_empty_key_empty_msg() {
        let key = [];
        let msg = [];
        let out = hmac_sha256(&key, &msg);
        assert_eq!(out.len(), 32);
        // deterministic check
        let out2 = hmac_sha256(&key, &msg);
        assert_eq!(out, out2);
    }

    #[test]
    fn hmac_sha256_key_eq_block_size() {
        let key = [0u8; 64]; // exactly BLOCK size
        let msg = b"test message";
        let out = hmac_sha256(&key, &msg);
        assert_eq!(out.len(), 32);
        let out2 = hmac_sha256(&key, &msg);
        assert_eq!(out, out2);
    }

    #[test]
    fn hmac_sha256_key_longer_than_block() {
        let key = [1u8; 128]; // > BLOCK
        let msg = b"another msg";
        let out = hmac_sha256(&key, &msg);
        assert_eq!(out.len(), 32);
        let out2 = hmac_sha256(&key, &msg);
        assert_eq!(out, out2);
    }

    #[test]
    fn ct_eq_returns_true_for_equal_slices() {
        let a = [0x01, 0x02, 0x03];
        let b = [0x01, 0x02, 0x03];
        assert!(ct_eq(&a, &b));
    }

    #[test]
    fn ct_eq_returns_false_for_different_or_mismatched_length() {
        let a = [0x01, 0x02, 0x03];
        let b = [0x01, 0x02, 0x04];
        assert!(!ct_eq(&a, &b));
        let c = [0x01, 0x02];
        assert!(!ct_eq(&a, &c));
    }

    #[test]
    #[should_panic = false] // ensure no panic on hostile input
    fn hmac_sha256_adversarial_large_input() {
        let key = vec![0xffu8; 10_000]; // huge key
        let msg = vec![0x00u8; 50_000]; // huge message
        // Should not panic; just compute
        let out = hmac_sha256(&key, &msg);
        assert_eq!(out.len(), 32);
        // Call again to verify determinism under load
        let out2 = hmac_sha256(&key, &msg);
        assert_eq!(out, out2);
    }
}
