# Burn execution exec-30fe14afd823

- ts: 2026-10-08T20:45:17Z
- lane: nvidia
- task_id: task-f2fd071c1f79
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for hmac_sha256 in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0771a60ffbfbde7f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11202
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-30fe14afd823"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-30fe14afd823.txt

## Output excerpt

#[cfg(test)]
mod tests_hmac_sha256 {
    use super::{hmac_sha256, ct_eq, unhex, sign_bytes, verify_sig_str, SIG_ALG};

    #[test]
    fn test_hmac_sha256_deterministic() {
        let key = b"secret";
        let msg = b"message";
        let a = hmac_sha256(key, msg);
        let b = hmac_sha256(key, msg);
        assert_eq!(a, b);
    }

    #[test]
    fn test_hmac_sha256_key_longer_than_block() {
        let key = vec![0xffu8; 65];
        let msg = b"test";
        let _ = hmac_sha256(&key, msg);
    }

    #[test]
    fn test_hmac_sha256_key_exact_block() {
        let key = [0x00u8; 64];
        let msg = b"";
        let _ = hmac_sha256(&key, msg);
    }

    #[test]
    fn test_ct_eq_length_mismatch() {
        let a = [1, 2, 3];
        let b = [1, 2];
        assert!(!ct_eq(&a, &b));
    }

    #[test]
    fn test_unhex_invalid() {
        assert!(unhex("zz").is_err());
        assert!(unhex("123").is_err());
    }

    #[test]
    fn test_verify_sig_str_malformed() {
        let key = b"key";
        let canonical = "canonical";
        let sig_missing_colon = "abcdef";
        assert!(verify_sig_str(key, sig_missing_colon, canonical).is_err());
        let sig_wrong_alg = format!("BAD:{}", hex(&[0u8; 32]));
        assert!(verify_sig_str(key, &sig_wrong_alg, canonical).is_err());
        let sig_non_hex = format!("{}:zz", SIG_ALG);
        assert!(verify_sig_str(key, &sig_non_hex, canonical).is_err());
    }
}
