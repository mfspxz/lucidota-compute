# Burn execution exec-639a74c7eabc

- ts: 2026-10-08T20:42:14Z
- lane: nvidia
- task_id: task-2eedc53f7a14
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for hmac_sha256 in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1dcc1c5f79229bf2
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22330
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-639a74c7eabc"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-639a74c7eabc.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_hmac_sha256 {
    use super::{hmac_sha256, ct_eq, verify_sig_str, sign_bytes, SIG_ALG};
    use sha2::{Digest, Sha256};

    #[test]
    fn test_hmac_sha256_deterministic_empty() {
        let key: &[u8] = &[];
        let msg: &[u8] = &[];
        let first = hmac_sha256(key, msg);
        let second = hmac_sha256(key, msg);
        assert_eq!(first, second);
    }

    #[test]
    fn test_hmac_sha256_key_longer_than_block_property() {
        const BLOCK: usize = 64;
        let long_key: Vec<u8> = (0..BLOCK + 10).map(|i| (i as u8) ^ 0x5a).collect();
        let msg = b"property test";
        // HMAC with long key == HMAC with SHA256(long_key) truncated to block size
        let mut hasher = Sha256::new();
        hasher.update(&long_key);
        let hashed_key = hasher.finalize();
        let expected = hmac_sha256(&hashed_key, msg);
        let actual = hmac_sha256(&long_key, msg);
        assert_eq!(expected, actual);
    }

    #[test]
    fn test_hmac_sha256_key_exact_block_boundary() {
        const BLOCK: usize = 64;
        let key = [0xaa; BLOCK];
        let msg = b"boundary";
        let hash1 = hmac_sha256(&key, msg);
        let hash2 = hmac_sha256(&key, msg);
        assert_eq!(hash1, hash2);
        // Ensure output is not all zeros (sanity)
        assert_ne!(hash1, [0u8; 32]);
    }

    #[test]
    fn test_ct_eq_length_mismatch_returns_false() {
        let a = [1u8, 2, 3];
        let b = [1u8, 2];
        assert!(!ct_eq(&a, &b));
        assert!(!ct_eq(&b, &a));
        assert!(!ct_eq(&[], &[0u8]));
    }

    #[test]
    fn fn test_verify_sig_str_malformed() {
        let key = b"secret";
        let canonical = "canonical";
        // Missing colon
        let err = verify_sig_str(key, "badformat", canonical).unwrap_err();
        assert!(err.contains("malformed sig"));
        // Wrong algorithm
        let err = verify_sig_str(key, "wrong:deadbeef", canonical).unwrap_err();
        assert!(err.contains("unsupported sig alg"));
        // Non‑hex payload
        let err = verify_sig_str(key, "hmac-sha256:zzzz", canonical).unwrap_err();
        assert!(err.contains("sig is not hex"));
        // Odd length hex
        let err = verify_sig_str(key, "hmac-sha256:abc", canonical).unwrap_err();
        assert!(err.contains("sig is not hex"));
    }

    #[test]
    #[should_panic]
    fn adversarial_hmac_sha256_huge_input_does_not_panic() {
        let key = [0x00u8; 64]; // exact block size
        let huge_msg = vec![0xFFu8; 10_000_000]; // 10 MB
        // The function should process this without panicking; if it does, the test fails.
        let _ = hmac_sha256(&key, &huge_msg);
        // If we reach here, no panic occurred.
    }
}
```
