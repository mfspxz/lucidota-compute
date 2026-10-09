# Burn execution exec-0fc7a3524ad8

- ts: 2026-10-08T20:55:09Z
- lane: nvidia
- task_id: task-35bb23f55659
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for hmac_sha256 in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d3ca7520c465a762
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19100
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0fc7a3524ad8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0fc7a3524ad8.txt

## Output excerpt

#[cfg(test)]
mod tests_hmac_sha256 {
    use super::{hmac_sha256, sign_bytes, verify_sig_str, SIG_ALG};

    #[test]
    fn test_hmac_vector1() {
        let key = hex::decode("0b0b0b0b0b0b0b0b0b0b0b0b0b0b0b0b0b0b0b0b").expect("key hex");
        let msg = b"Hi There";
        let expected = hex::decode("b0344c61d8db38535ca8afceaf0bf12b881dc200c9833da726e9376c2e32cff7")
            .expect("expected hex");
        let got = hmac_sha256(&key, msg);
        assert_eq!(got, expected);
    }

    #[test]
    fn test_hmac_vector2() {
        let key = hex::decode("4a656665").expect("key hex"); // "Jefe"
        let msg = b"what do ya want for nothing?";
        let expected = hex::decode("5bdcc146bf60754e6a042426089575c75a003f089d2739839dec58b964ec3843")
            .expect("expected hex");
        let got = hmac_sha256(&key, msg);
        assert_eq!(got, expected);
    }

    #[test]
    fn test_hmac_boundary_key_len() {
        // key exactly 64 bytes (block size)
        let key_64 = [0xaa; 64];
        let msg = b"test";
        let got_64 = hmac_sha256(&key_64, msg);
        // key 65 bytes (> block) should be hashed first
        let mut key_65 = [0xaa; 65];
        let got_65 = hmac_sha256(&key_65, msg);
        // they must differ (property test)
        assert_ne!(got_64, got_65);
    }

    #[test]
    fn test_verify_sig_str_error_malformed() {
        let key = b"secret";
        let canon = "canonical";
        let bad_sig = "HS256:nothex:extra";
        assert!(verify_sig_str(key, bad_sig, canon).is_err());
    }

    #[test]
    fn test_verify_sig_str_error_wrong_alg() {
        let key = b"secret";
        let canon = "canonical";
        let sig = "BADALG:abcd1234";
        assert!(verify_sig_str(key, sig, canon).is_err());
    }

    #[test]
    fn test_adversarial_sig_with_extra_colon_and_nonhex() {
        // Hostile caller tries to confuse parsing with extra colons and non‑hex chars
        let key = b"k";
        let canon = "msg";
        let sig = "HS256:GG:ZZ:!!"; // contains non‑hex and extra colon
        assert_eq!(
            verify_sig_str(key, sig, canon).unwrap_err(),
            "envelope: sig is not hex"
        );
    }
}
