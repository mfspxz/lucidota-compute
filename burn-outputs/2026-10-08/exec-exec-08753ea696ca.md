# Burn execution exec-08753ea696ca

- ts: 2026-10-08T20:38:59Z
- lane: nvidia
- task_id: task-e5a7144de18c
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for hmac_sha256 in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5d737e79b7308702
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21502
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-08753ea696ca"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-08753ea696ca.txt

## Output excerpt

#[cfg(test)]
mod tests_hmac_sha256 {
    use super::*;
    use sha2::{Hmac, Mac, Sha256};

    #[test]
    fn hmac_matches_reference_empty() {
        let key = b"";
        let msg = b"";
        let got = hmac_sha256(key, msg);
        let mut mac = Hmac::<Sha256>::new_from_slice(key).expect("key can be empty");
        mac.update(msg);
        let expected = mac.finalize().into_bytes();
        assert_eq!(got, expected);
    }

    #[test]
    fn hmac_matches_reference_key_longer_than_block() {
        let key = vec![0x00u8; 100]; // >64
        let msg = b"hello";
        let got = hmac_sha256(&key, msg);
        let mut mac = Hmac::<Sha256>::new_from_slice(&key).expect("valid key");
        mac.update(msg);
        let expected = mac.finalize().into_bytes();
        assert_eq!(got, expected);
    }

    #[test]
    fn hmac_is_deterministic_and_avalanche() {
        let key = b"secret";
        let msg1 = b"message";
        let msg2 = vec![0xFFu8; 128];
        let mac1 = hmac_sha256(key, msg1);
        let mac2 = hmac_sha256(key, msg1);
        assert_eq!(mac1, mac2);
        let mac3 = hmac_sha256(key, &msg2);
        assert_ne!(mac1, mac3);
        let mut msg3 = msg1.to_vec();
        msg3[0] ^= 0x01;
        let mac4 = hmac_sha256(key, &msg3);
        assert_ne!(mac1, mac4);
    }

    #[test]
    fn verify_sig_str_rejects_malformed() {
        let key = b"key";
        assert!(verify_sig_str(key, "nomiddle", "data").is_err());
        assert!(verify_sig_str(key, "bad:abcd", "data").is_err());
        assert!(verify_sig_str(key, "hmacsha256:zzzz", "data").is_err());
        assert!(verify_sig_str(key, "hmacsha256:abc", "data").is_err());
    }

    #[test]
    fn verify_sig_str_detects_tampered_signature() {
        let key = b"mykey";
        let canon = b"canonical";
        let good = sign_bytes(key, std::str::from_utf8(canon).unwrap());
        let mut tampered = good.clone();
        if let Some(pos) = tampered.find(':') {
            let after = &tampered[pos + 1..];
            let mut chars: Vec<char> = after.chars().collect();
            if !chars.is_empty() {
                chars[0] = if chars[0] == '0' { '1' } else { '0' };
                let new_hex: String = chars.iter().collect();
                tampered.replace_range(pos +
