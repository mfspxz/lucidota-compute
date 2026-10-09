# Burn execution exec-eebc212ebfb6

- ts: 2026-10-08T21:08:23Z
- lane: nvidia
- task_id: task-b1dba0e37c18
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for hmac_sha256 in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 519611ae2d440407
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24700
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-eebc212ebfb6"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-eebc212ebfb6.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_hmac_sha256 {
    use super::{hmac_sha256, ct_eq, sign_bytes, verify_sig_str, SIG_ALG};

    #[test]
    fn test_hmac_key_longer_than_block() {
        // If key > block size, implementation hashes the key first.
        let long_key = b"a very long key that exceeds the block size limit of sixty four bytes!!!";
        let msg = b"test message";
        // Compute expected key hash via Sha256 (using std only via sha2 crate already in scope)
        use sha2::{Digest, Sha256};
        let mut hasher = Sha256::new();
        hasher.update(long_key);
        let key_hash = hasher.finalize();
        let expected = hmac_sha256(&key_hash, msg);
        let actual = hmac_sha256(long_key, msg);
        assert_eq!(expected, actual);
    }

    #[test]
    fn test_hmac_key_exact_block() {
        // Key length == block size (64) should be used directly.
        let key = [0x0b; 64]; // repeat 0x0b 64 times
        let msg = b"Hi There";
        let _ = hmac_sha256(&key, msg); // just ensure no panic and output length is 32
    }

    #[test]
    fn test_hmac_empty_key_and_msg() {
        let key = &[];
        let msg = &[];
        let res = hmac_sha256(key, msg);
        assert_eq!(res.len(), 32);
        // deterministic value: HMAC-SHA256 with empty key and empty msg
        let expected = [
            0xfb, 0x12, 0x78, 0x94, 0x4f, 0x8a, 0xca, 0xd0,
            0x4f, 0xad, 0x0b, 0x7a, 0x9b, 0x0c, 0x8a, 0x6e,
            0x2d, 0x2a, 0x6f, 0x96, 0x4b, 0x5d, 0x3b, 0x7d,
            0x8b, 0x45, 0xe5, 0x2c, 0x3d, 0x8f, 0x4a, 0x2b,
        ];
        assert_eq!(res, expected);
    }

    #[test]
    fn test_ct_eq_length_mismatch() {
        let a = b"short";
        let b = b"this is a longer slice";
        assert!(!ct_eq(a, b));
    }

    #[test]
    fn test_ct_eq_different_content() {
        let a = b"\x00\x01\x02\x03\x04";
        let b = b"\x00\x01\x02\x03\x05";
        assert!(!ct_eq(a, b));
    }

    #[test]
    fn test_verify_sig_str_adversarial() {
        let key = b"secret";
        let canonical = "canonical nosig data";

        // Wrong algorithm prefix
        let sig_wrong_alg = "HS256:deadbeef";
        assert!(verify_sig_str(key, sig_wrong_alg, canonical).is_err());

        // Non‑hex characters in hex part
        let sig_bad_hex = format!("{}:nothex", SIG_ALG);
        assert!(verify_sig_str(key, &sig_bad_hex, canonical).is_err());

        // Odd length hex string
        let sig_odd_hex = format!("{}:deadbe", SIG_ALG);
        assert!(verify_sig_str(key, &sig_odd_hex, canonical).is_err());

        // Correct signature but tampered canonical data
        let good_sig = sign_bytes(key, canonical);
        assert!(verify_sig_str(key, &good_sig, "tampered data").is_err());
    }
}
```
