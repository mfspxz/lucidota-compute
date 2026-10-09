# Burn execution exec-f364b9e54673

- ts: 2026-10-08T20:32:33Z
- lane: nvidia
- task_id: task-f956157fa014
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for hmac_sha256 in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: acaa7ddde0872425
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22607
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f364b9e54673"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f364b9e54673.txt

## Output excerpt

#[cfg(test)]
mod tests_hmac_sha256 {
    use super::{hmac_sha256, sign_bytes, verify_sig_str, SIG_ALG};

    #[test]
    fn test_hmac_deterministic_and_length() {
        let key = b"secret";
        let msg = b"message";
        let first = hmac_sha256(key, msg);
        let second = hmac_sha256(key, msg);
        assert_eq!(first, second);
        assert_eq!(first.len(), 32);
    }

    #[test]
    fn test_hmac_key_boundary_cases() {
        let msg = b"test";
        // empty key
        let out0 = hmac_sha256(&[], msg);
        assert_eq!(out0.len(), 32);
        // key exactly block size (64)
        let key64 = [0x00u8; 64];
        let out64 = hmac_sha256(&key64, msg);
        assert_eq!(out64.len(), 32);
        // key one byte over block size triggers inner hash of key
        let mut key65 = [0x00u8; 65];
        key65[0] = 0x01;
        let out65 = hmac_sha256(&key65, msg);
        assert_eq!(out65.len(), 32);
        // different keys give different outputs (high probability)
        assert!(out0 != out64);
        assert!(out64 != out65);
    }

    #[test]
    fn test_hmac_message_boundary_cases() {
        let key = b"key";
        // empty message
        let out_empty = hmac_sha256(key, &[]);
        assert_eq!(out_empty.len(), 32);
        // one‑byte message
        let out_one = hmac_sha256(key, &[0x42]);
        assert_eq!(out_one.len(), 32);
        // block‑size message
        let msg64 = [0xFFu8; 64];
        let out64 = hmac_sha256(key, &msg64);
        assert_eq!(out64.len(), 32);
        // ensure outputs differ
        assert!(out_empty != out_one);
        assert!(out_one != out64);
    }

    #[test]
    fn test_verify_sig_str_malformed_sig() {
        let key = b"key";
        let canon = "canonical";
        // missing colon
        let err = verify_sig_str(key, "noColon", canon).unwrap_err();
        assert!(err.contains("malformed sig"));
        // non‑hex after colon
        let err = verify_sig_str(key, "HS256:zz", canon).unwrap_err();
        assert!(err.contains("sig is not hex"));
        // odd length hex
        let err = verify_sig_str(key, "HS256:abc", canon).unwrap_err();
        assert!(err.contains("sig is not hex"));
    }

    #[test]
    fn test_verify_sig_str_wrong_alg() {
        let key = b"key";
        let canon = "canonical";
        let bad_alg = format!("BAD:{}", hex::encode([0u8; 32]));
        let err = verify_sig_str(key, &bad_alg, canon).unwrap_err();
        assert!(err.contains("unsupported sig alg"));
    }

    #[test]
    fn test_adversarial_forgery_attempt() {
        let key = b"secret_key";
        let canon = "canonical_envelope_without_seal";
        // generate a random-looking signature that is *not* the true MAC
        let fake_hex = "deadbeefdeadbeefdeadbeefdeadbeefdeadbeefdeadbeefdeadbeefdeadbeef";
        let fake_sig = format!("{}:{}", SIG_ALG, fake_hex);
        // verification must fail
        assert!(verify_sig_str(key, &fake_sig, canon).is_err());
        // eve
