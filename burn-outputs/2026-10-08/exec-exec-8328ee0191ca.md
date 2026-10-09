# Burn execution exec-8328ee0191ca

- ts: 2026-10-08T21:02:01Z
- lane: nvidia
- task_id: task-63b60d07e032
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for hmac_sha256 in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b711decce3600854
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 39365
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8328ee0191ca"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8328ee0191ca.txt

## Output excerpt

#[cfg(test)]
mod tests_hmac_sha256 {
    use super::*;
    use sha2::{Digest, Sha256};

    #[test]
    fn test_hmac_sha256_known_vector() {
        // RFC 4231 test case 1
        let key = [0x0b; 20];
        let msg = b"Hi There";
        let expected = hex::decode("b0344c61d8db38535ca8afceaf0bf12b881dc200c9833da726e9376c2e32cff7")
            .expect("valid hex");
        let got = hmac_sha256(&key, msg);
        assert_eq!(got, expected);
    }

    #[test]
    fn test_hmac_sha256_key_longer_than
