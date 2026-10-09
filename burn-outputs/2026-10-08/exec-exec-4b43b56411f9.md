# Burn execution exec-4b43b56411f9

- ts: 2026-10-08T20:19:38Z
- lane: nvidia
- task_id: task-43ba903ec2ab
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for hmac_sha256 in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4158800b825565f3
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22496
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4b43b56411f9"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4b43b56411f9.txt

## Output excerpt

#[cfg(test)]
mod tests_hmac_sha256 {
    use super::{hmac_sha256, ct_eq, sign_bytes, verify_sig_str, SIG_ALG};
    use sha2::{Digest, Sha256};

    #[test]
    fn test_hmac_sha256_rfc2202_case1() {
        let key = [0x0b; 16];
        let msg = b"Hi There";
        let expected = [
            0xb0, 0x34, 0x4c, 0x61, 0xd8, 0xdb, 0x38, 0x53,
            0x5c, 0xa8, 0xaf, 0xce, 0xaf, 0x0b, 0x0f,
