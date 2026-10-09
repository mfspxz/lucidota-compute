# Burn execution exec-dedaf8909709

- ts: 2026-10-08T20:51:58Z
- lane: nvidia
- task_id: task-3c2f8fccdda8
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for hmac_sha256 in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3ac6fbdf1cef3533
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23995
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-dedaf8909709"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-dedaf8909709.txt

## Output excerpt

#[cfg(test)]
mod tests_hmac_sha256 {
    use super::*;
    use sha2::{Digest, Sha256};

    #[test]
    fn hmac_empty_key_empty_msg() {
        let key = [];
        let msg = [];
        let expected = unhex("b613679a0814d9ec772f95d778c35fc5ff1697c493715653c6c712144292c5ad")
            .expect("valid hex");
        assert_eq!(hmac_sha256(&key, &msg), expected);
    }

    #[test]
    fn hmac_rfc2202_case1() {
        let key = [0x0b; 20];
        let msg = b"Hi There";
        let expected = unhex("b0344c61d8db38535ca8afceaf0bf12b881dc200c9833da726e9376c2e32cff7")
            .expect("valid hex");
        assert_eq!(hmac_sha256(&key, &msg), expected);
    }

    #[test]
    fn hmac_key_larger_than_block() {
        let key = [0xaa; 80];
        let msg = b"Test Using Larger Than Block-Size Key - Hash Key First";
        let expected = unhex("60e431591ee0b67f0d8a26aacbf5b77f8e0bc6213728c5140546040f0ee37f54")
            .expect("valid hex");
        assert_eq!(hmac_sha256(&key, &msg), expected);
    }

    #[test]
    fn hmac_zero_key_large_msg_no_panic() {
        let key = [];
        let msg = vec![0xFFu8; 1024];
        // Should not panic; just compute something.
        let _ = hmac_sha256(&key, &msg);
    }

    #[test]
    fn hmac_large_key_zero_msg_no_panic() {
        let key = [0x3Cu8; 128]; // > block size
        let msg = [];
        let _ = hmac_sha256(&key, &msg);
    }

    #[test]
    fn hmac_adversarial_random_vs_reference() {
        use rand::Rng;
        let mut rng = rand::thread_rng();
        let key_len = rng.gen_range(0..200);
        let msg_len = rng.gen_range(0..500);
        let key: Vec<u8> = (0..key_len).map(|_| rng.gen()).collect();
        let msg: Vec<u8> = (0..msg_len).map(|_| rng.gen()).
