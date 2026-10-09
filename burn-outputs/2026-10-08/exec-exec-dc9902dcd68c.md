# Burn execution exec-dc9902dcd68c

- ts: 2026-10-08T20:48:37Z
- lane: nvidia
- task_id: task-f4dacda1e921
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for hmac_sha256 in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: bd248ac9593fe42e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17738
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-dc9902dcd68c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-dc9902dcd68c.txt

## Output excerpt

#[cfg(test)]
mod tests_hmac_sha256 {
    use super::hmac_sha256;
    use sha2::{Digest, Sha256};

    #[test]
    fn test_hmac_empty_key() {
        let key = &[];
        let msg = b"Hello World";
        let out = hmac_sha256(key, msg);
        assert_eq!(out.len(), 32);
        assert_eq!(out, hmac_sha256(key, msg));
    }

    #[test]
    fn test_hmac_key_exact_block() {
        let key = [0x0b; 64];
        let msg = b"Hi There";
        let out = hmac_sha256(&key, msg);
        assert_eq!(out.len(), 32);
        assert_eq!(out, hmac_sha256(&key, msg));
    }

    #[test]
    fn test_hmac_key_longer_than_block() {
        let key = vec![0xaa; 100];
        let msg = b"test";
        let out = hmac_sha256(&key, msg);
        assert_eq!(out.len(), 32);

        let hashed_key = Sha256::digest(&key);
        let mut kb = [0u8; 64];
        kb[..32].copy_from_slice(&hashed_key);
        let mut ipad = [0x36u8; 64];
        let mut opad = [0x5cu8; 64];
        for i in 0..64 {
            ipad[i] ^= kb[i];
            opad[i] ^= kb[i];
        }
        let mut inner = Sha256::new();
        inner.update(&ipad);
        inner.update(msg);
        let inner_hash = inner.finalize();
        let mut outer = Sha256::new();
        outer.update(&opad);
        outer.update(&inner_hash);
        let expected = outer.finalize();
        assert_eq!(out, expected.into());
    }

    #[test]
    fn test_hmac_sensitivity_to_key() {
        let key1 = b"key";
        let key2 = b"keY";
        let msg = b"msg";
        let out1 = hmac_sha256(key1, msg);
        let out2 = hmac_sha256(key2, msg);
        assert_ne!(out1, out2);
    }

    #[test]
    fn test_hmac_sensitivity_to_message() {
        let key = b"secret";
        let msg1 = b"msg";
        let msg2 = b"msG";
        let out1 = hmac_sha256(key, msg1);
        let out2 = hmac_sha256(key, msg2);
        assert_ne!(out1, out2);
    }

    #[test]
    fn test_hmac_large_inputs_no_panic() {
        let key = vec![0xffu8; 10_000];
        let msg = vec![0x01u8; 100_000];
        let result = std::panic::catch_unwind(|| hmac_sha256(&key, &msg));
        assert!(result.is_ok());
        let out = result.unwrap();
        assert_eq!(out.len(), 32);
    }
}
